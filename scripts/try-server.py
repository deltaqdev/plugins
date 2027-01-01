#!/usr/bin/env python3
"""Start a plugin's language server on its sample and check that it understood.

    scripts/try-server.py plugins/<name> <server> [--with plugins/<other>]...

The server runs under sandbox-exec: no network but the hosts its manifest
states, through a proxy, and no writes outside a temp folder. `--with` loads
another plugin for `extends` and `relay`. macOS only.
"""

import argparse
import gzip
import hashlib
import json
import os
import platform
import queue
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
import urllib.request
from pathlib import Path

# Rexa's built-in language names by file (a plugin's `[[language]]` adds to them),
# and the `languageId` Rexa sends for them.
LANGUAGES = {
    "ts": "typescript", "tsx": "tsx", "js": "javascript", "jsx": "jsx", "html": "html",
    "css": "css", "scss": "css", "yaml": "yaml", "yml": "yaml", "sh": "bash", "php": "php",
    "prisma": "prisma", "graphql": "graphql", "py": "python", "json": "json", "jsonc": "jsonc",
    "vue": "vue", "svelte": "svelte", "astro": "astro", "toml": "toml", "tf": "hcl",
    "md": "markdown", "lua": "lua", "c": "c", "cpp": "cpp", "zig": "zig", "sql": "sql",
    "proto": "proto", "cmake": "cmake",
}
FILENAMES = {"Dockerfile": "dockerfile", "CMakeLists.txt": "cmake"}
LANGUAGE_IDS = {
    "bash": "shellscript", "jsx": "javascriptreact", "tsx": "typescriptreact",
    "proto": "proto3", "make": "makefile",
}
TIMEOUT = 90


def say(text):
    print(text, flush=True)


def platform_key():
    machine = {"arm64": "aarch64"}.get(platform.machine(), platform.machine())
    return f"darwin-{machine}"


def merge(into, more):
    """Objects deep, arrays appended."""
    if isinstance(into, dict) and isinstance(more, dict):
        for key, value in more.items():
            into[key] = merge(into[key], value) if key in into else value
        return into
    if isinstance(into, list) and isinstance(more, list):
        return into + more
    return more


def fill(value, places):
    if isinstance(value, str):
        if value.startswith("~/"):
            value = str(Path.home() / value[2:])
        for name, path in places.items():
            value = value.replace("${" + name + "}", str(path))
        return value
    if isinstance(value, list):
        return [fill(item, places) for item in value]
    if isinstance(value, dict):
        return {key: fill(item, places) for key, item in value.items()}
    return value


class Proxy:
    """CONNECT only, to the stated hosts, as Rexa's proxy does."""

    def __init__(self, hosts, observe):
        self.hosts, self.observe = set(hosts), observe
        self.asked = {}
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.port = self.listener.getsockname()[1]
        threading.Thread(target=self.accept, daemon=True).start()

    def accept(self):
        while True:
            try:
                client, _ = self.listener.accept()
            except OSError:
                return
            threading.Thread(target=self.serve, args=(client,), daemon=True).start()

    def serve(self, client):
        with client:
            head = b""
            while b"\r\n\r\n" not in head:
                piece = client.recv(4096)
                if not piece:
                    return
                head += piece
            words = head.split()
            host, _, port = words[1].decode().partition(":")
            allowed = words[0] == b"CONNECT" and port == "443" and (self.observe or host in self.hosts)
            self.asked[host] = allowed
            if not allowed:
                client.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
                return
            with socket.create_connection((host, 443), timeout=20) as server:
                client.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
                back = threading.Thread(target=pipe, args=(server, client), daemon=True)
                back.start()
                pipe(client, server)
                back.join(5)


def pipe(source, target):
    try:
        while piece := source.recv(65536):
            target.sendall(piece)
        target.shutdown(socket.SHUT_WR)
    except OSError:
        return


class Server:
    """One server process, answered the way Rexa's client answers it."""

    def __init__(self, name, command, env, root, settings, log, inbox):
        self.name, self.settings, self.inbox = name, settings, inbox
        self.log = log
        self.process = subprocess.Popen(
            command, cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=log.open("wb"), start_new_session=True,
        )
        self.next_id = 0
        self.lock = threading.Lock()
        threading.Thread(target=self.read, daemon=True).start()

    def send(self, message):
        body = json.dumps({"jsonrpc": "2.0", **message}).encode()
        with self.lock:
            try:
                self.process.stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
                self.process.stdin.flush()
            except (BrokenPipeError, ValueError):
                pass

    def request(self, method, params, tag):
        self.next_id += 1
        self.send({"id": self.next_id, "method": method, "params": params})
        self.inbox.expected[(self.name, self.next_id)] = tag
        return self.next_id

    def notify(self, method, params):
        self.send({"method": method, "params": params})

    def read(self):
        stream = self.process.stdout
        while True:
            length = None
            while (line := stream.readline()) not in (b"\r\n", b""):
                key, _, value = line.decode().partition(":")
                if key.lower() == "content-length":
                    length = int(value)
            if not line or length is None:
                self.inbox.queue.put((self, None))
                return
            self.inbox.queue.put((self, json.loads(stream.read(length))))

    def configured(self, section):
        value = self.settings
        for part in section.split(".") if section else []:
            value = value.get(part) if isinstance(value, dict) else None
        return value

    def answer(self, message):
        method, params = message["method"], message.get("params") or {}
        if method == "workspace/configuration":
            result = [self.configured(item.get("section")) for item in params.get("items", [])]
        elif method.startswith(("client/", "window/workDoneProgress")) or method.endswith(
            ("/refresh", "workspaceFolders")
        ):
            result = None
        else:
            error = {"code": -32601, "message": f"{method} is not supported"}
            self.send({"id": message["id"], "error": error})
            return
        self.send({"id": message["id"], "result": result})

    def stop(self):
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        self.process.wait()


class Inbox:
    def __init__(self):
        self.queue = queue.Queue()
        self.expected = {}


def manifests(folders):
    out = []
    for folder in folders:
        with open(folder / "plugin.toml", "rb") as file:
            out.append((folder, tomllib.load(file)))
    return out


def install_npm(plugin, section, work):
    packages = work / f"packages-{section['name']}"
    if packages.is_dir():
        return packages
    packages.mkdir()
    for name in ("package.json", "deno.lock"):
        shutil.copy(plugin / section["npm"]["packages"] / name, packages / name)
    (packages / "deno.json").write_text('{"nodeModulesDir":"manual"}\n')
    deno_install(packages, work)
    return packages


def deno_install(folder, work):
    done = subprocess.run(
        [deno(), "install", "--frozen"], cwd=folder, capture_output=True, text=True,
        env={**os.environ, "DENO_DIR": str(work / "deno"), "DENO_NO_UPDATE_CHECK": "1"},
    )
    if done.returncode:
        raise RuntimeError(f"deno install failed: {done.stderr.strip()}")


def deno():
    return shutil.which(os.environ.get("REXA_DENO", "deno"))


def language_of(file, loaded):
    """As Rexa names it: whole file name, then the longest extension, plugins first."""
    declared = [language for _, manifest in loaded for language in manifest.get("language", [])]
    for language in declared:
        if file.name in language.get("filenames", []):
            return language["name"]
    if file.name in FILENAMES:
        return FILENAMES[file.name]
    matches = [
        (len(extension), language["name"])
        for language in declared
        for extension in language.get("extensions", [])
        if file.name.endswith(f".{extension}")
    ]
    if matches:
        return max(matches)[1]
    if file.suffix[1:] in LANGUAGES:
        return LANGUAGES[file.suffix[1:]]
    raise RuntimeError(f"no language is known for {file.name}")


def on_path(command):
    program = shutil.which(command)
    if not program:
        raise RuntimeError(f"{command} is not on PATH, and the manifest has no download")
    return Path(program)


def install_download(section, work):
    download = section["download"].get(platform_key())
    if not download:
        raise RuntimeError(f"no download for {platform_key()}")
    with urllib.request.urlopen(download["url"]) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != download["sha256"]:
        raise RuntimeError("the download does not match its sha256")
    folder = work / f"download-{section['name']}"
    folder.mkdir()
    binary = folder / download["binary"]
    kind = download.get("kind", "archive")
    if kind == "archive":
        archive = work / "archive"
        archive.write_bytes(data)
        subprocess.run(["tar", "-xf", archive, "-C", folder], check=True)
        archive.unlink()
    else:
        binary.parent.mkdir(parents=True, exist_ok=True)
        binary.write_bytes(gzip.decompress(data) if kind == "gzip" else data)
        binary.chmod(0o755)
    if not binary.is_file():
        raise RuntimeError(f"the download has no {download['binary']}")
    return binary


def strict_profile(read, write, deny):
    """What rexa-process/src/sandbox.rs grants a server, and no more."""
    system = [
        "/usr", "/bin", "/sbin", "/System", "/Library", "/opt", "/nix/store",
        "/private/etc/ssl", "/private/var/db/xcode_select_link", "/private/var/select",
    ]
    selected = Path("/private/var/db/xcode_select_link")
    if selected.is_symlink():
        folder = Path(os.readlink(selected))
        system.append(next((str(a) for a in [folder, *folder.parents] if a.suffix == ".app"), str(folder)))
    # _CS_DARWIN_USER_TEMP_DIR, which `os.confstr_names` leaves out.
    system.append(os.path.realpath(os.confstr(65537)) + "/xcrun_db")
    rules = "".join(f'(allow file-read* (subpath "{path}"))' for path in [*system, *read])
    return (
        '(version 1)(deny default)(import "system.sb")(allow process-fork)(allow process-exec)'
        "(allow signal (target same-sandbox))(allow sysctl-read)(allow file-read-metadata)"
        + rules
        + "".join(f'(allow file-read* file-write* (subpath "{path}"))' for path in write)
        + "".join(f'(deny file-read* file-write* (subpath "{path}"))' for path in deny)
        + "(deny network*)"
    )


def start(loaded, plugin, section, work, root, inbox, proxy_port, strict):
    name = section["name"]
    cache = work / f"cache-{name}"
    places = {"cache": cache, "project_cache": cache / "project", "project": root}
    (cache / "project").mkdir(parents=True)
    packages = install_npm(plugin, section, work) if "npm" in section else None
    if packages:
        places["packages"] = packages
    (cache / "project" / "tmp").mkdir()
    env = {key: os.environ[key] for key in ("HOME", "USER", "SHELL", "LANG", "PATH") if key in os.environ}
    env["TMPDIR"] = str(cache / "project" / "tmp")
    env.update(fill(section.get("env", {}), places))
    options = fill(section.get("initialization_options"), places)
    extensions = []
    for other, manifest in loaded:
        for extending in manifest.get("language_server", []):
            for extension in extending.get("extends", []):
                if extension["server"] != name:
                    continue
                theirs = install_npm(other, extending, work)
                extra = fill(extension.get("initialization_options", {}), {"packages": theirs})
                options = merge(options or {}, extra)
                extensions.append(theirs)
    args = fill(section.get("args", []), places)
    read = [Path(path) for path in fill(section["sandbox"].get("read", []), places)]
    if packages:
        env.update(DENO_DIR=str(cache / "deno"), DENO_NO_PACKAGE_JSON="1", DENO_NO_UPDATE_CHECK="1")
        command = [
            deno(), "run", "-A", "--cached-only", "--no-lock", "--config",
            str(packages / "deno.json"), str(packages / section["npm"]["entry"]), *args,
        ]
    else:
        program = install_download(section, work) if "download" in section else on_path(section["command"])
        command = [str(program), *args]
    profile = (
        '(version 1)(allow default)(deny network*)(deny file-write*)'
        f'(allow file-write* (subpath "{work}") (literal "/dev/null"))'
    )
    write, deny = (
        [Path(path) for path in fill(section["sandbox"].get(key, []), places)] for key in ("write", "deny")
    )
    if strict:
        if packages:
            granted = [packages, Path(deno()).resolve().parent]
        elif "download" in section:
            granted = [work / f"download-{name}"]
        else:
            granted = [program.resolve()]
        profile = strict_profile([root, *granted, *extensions, *read], [cache, *write], deny)
    if proxy_port:
        profile += f'(allow network-outbound (remote ip "localhost:{proxy_port}"))'
        profile += "(allow system-socket)"
        url = f"http://127.0.0.1:{proxy_port}"
        env.update(HTTPS_PROXY=url, https_proxy=url, HTTP_PROXY=url, http_proxy=url)
    server = Server(
        name, ["/usr/bin/sandbox-exec", "-p", profile, *command], env, root,
        fill(section.get("settings"), places), work / f"{name}.log", inbox,
    )
    server.options = options
    server.section = section
    return server


def initialize(server, root):
    uri = root.as_uri()
    markup = ["markdown", "plaintext"]
    server.request("initialize", {
        "processId": None,  # Rexa sends none
        "rootUri": uri,
        "workspaceFolders": [{"uri": uri, "name": root.name}],
        "initializationOptions": server.options,
        "capabilities": {
            "workspace": {"workspaceFolders": True, "configuration": True, "applyEdit": True},
            "textDocument": {
                "synchronization": {"didSave": True},
                "hover": {"contentFormat": markup},
                "completion": {"completionItem": {"snippetSupport": True}},
                "publishDiagnostics": {"relatedInformation": True},
            },
            "window": {"workDoneProgress": True},
            "general": {"positionEncodings": ["utf-16"]},
        },
    }, "initialize")


def run(arguments, work):
    plugin = arguments.plugin.resolve()
    loaded = manifests([plugin, *(other.resolve() for other in arguments.others)])
    section = next(
        (entry for entry in loaded[0][1].get("language_server", []) if entry["name"] == arguments.server),
        None,
    )
    if not section:
        raise RuntimeError("the plugin has no such server")
    root = work / "project"
    shutil.copytree(arguments.sample or plugin / "samples" / arguments.server, root)
    if (root / "deno.lock").is_file():
        deno_install(root, work)
    expect = json.loads((root / "expect.json").read_text())

    wanted = [(plugin, section)]
    relay = section.get("relay")
    if relay:
        target = next(
            ((other, entry) for other, manifest in loaded[1:]
             for entry in manifest.get("language_server", []) if entry["name"] == relay["server"]),
            None,
        )
        if target:
            wanted.append(target)
    hosts = [host for _, entry in wanted for host in entry["sandbox"].get("network", [])]
    proxy = Proxy(hosts, arguments.observe) if hosts or arguments.observe else None
    inbox = Inbox()
    servers = []
    try:
        for owner, entry in wanted:
            servers.append(start(loaded, owner, entry, work, root, inbox, proxy and proxy.port, arguments.strict))
            initialize(servers[-1], root)
        return converse(servers, relay, expect, root, inbox, language_of(root / expect["file"], loaded))
    except RuntimeError as error:
        tails = "".join(
            f"\n--- {server.name}\n" + server.log.read_text(errors="replace")[-2000:]
            for server in servers
        )
        raise RuntimeError(f"{error}{tails}") from None
    finally:
        for server in servers:
            server.stop()
        if proxy:
            proxy.listener.close()
            for host, allowed in sorted(proxy.asked.items()):
                print(f"host {host} {'allowed' if allowed else 'refused'}", file=sys.stderr)


def converse(servers, relay, expect, root, inbox, language):
    file = root / expect["file"]
    uri = file.as_uri()
    document = {"uri": uri}
    wanted = expect.get("diagnostic") or expect["contains"]
    ready, heard = set(), []
    deadline = time.monotonic() + TIMEOUT
    ask_at = None
    while time.monotonic() < deadline:
        if ask_at and time.monotonic() >= ask_at:
            ask_at = time.monotonic() + 1.5
            for server in servers:
                if server.name not in ready:
                    continue
                for key, method in (("hover", "textDocument/hover"), ("completion", "textDocument/completion")):
                    if key in expect:
                        line, character = expect[key]
                        position = {"line": line, "character": character}
                        server.request(method, {"textDocument": document, "position": position}, "asked")
                if "diagnostic" in expect and server.capabilities.get("diagnosticProvider"):
                    server.request("textDocument/diagnostic", {"textDocument": document}, "asked")
        try:
            server, message = inbox.queue.get(timeout=0.2)
        except queue.Empty:
            continue
        if message is None:
            raise RuntimeError(f"{server.name} stopped, exit {server.process.wait()}")
        method = message.get("method")
        if os.environ.get("TRY_DEBUG"):
            print(server.name, json.dumps(message)[:600], file=sys.stderr)
        if method and "id" in message:
            server.answer(message)
        elif method == "textDocument/publishDiagnostics":
            found = [entry["message"] for entry in message["params"]["diagnostics"]]
            heard += found
            if "diagnostic" in expect and message["params"]["uri"] == uri:
                for text in found:
                    if wanted in text:
                        return f"{server.name}: diagnostic {text.splitlines()[0]!r}"
        elif relay and method == relay["notification"] and len(servers) > 1:
            for number, command, payload in relay_calls(message["params"]):
                target = servers[1]
                target.request(
                    "workspace/executeCommand",
                    {"command": relay["command"], "arguments": [command, payload]},
                    ("relay", server, number),
                )
        elif not method:
            tag = inbox.expected.pop((server.name, message.get("id")), None)
            result = message.get("result")
            if tag == "initialize":
                if "error" in message:
                    raise RuntimeError(f"initialize: {message['error']['message']}")
                server.capabilities = result["capabilities"]
                server.notify("initialized", {})
                if server.settings is not None:
                    server.notify("workspace/didChangeConfiguration", {"settings": server.settings})
                ids = server.section.get("language_ids", {})
                server.notify("textDocument/didOpen", {"textDocument": {
                    "uri": uri, "version": 1, "text": file.read_text(),
                    "languageId": ids.get(language) or LANGUAGE_IDS.get(language, language),
                }})
                ready.add(server.name)
                ask_at = time.monotonic() + 1
            elif isinstance(tag, tuple):
                body = result.get("body") if isinstance(result, dict) else result
                tag[1].notify(relay["response"], [[tag[2], body]])
            elif tag == "asked":
                if "diagnostic" in expect:
                    for entry in (result or {}).get("items", []):
                        heard.append(entry["message"])
                        if wanted in entry["message"]:
                            return f"{server.name}: diagnostic {entry['message'].splitlines()[0]!r}"
                elif result and wanted in json.dumps(result):
                    kind = "hover" if "hover" in expect else "completion"
                    return f"{server.name}: {kind} contains {wanted!r}"
                if "error" in message:
                    heard.append(message["error"]["message"])
    raise RuntimeError(f"no {wanted!r} in {TIMEOUT}s; heard {sorted(set(heard))[:8]}")


def relay_calls(params):
    """`[[id, command, args]]`, or one such triple."""
    return params if params and isinstance(params[0], list) else [params]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("plugin", type=Path)
    parser.add_argument("server")
    parser.add_argument("--with", dest="others", type=Path, action="append", default=[])
    parser.add_argument("--sample", type=Path, help="instead of samples/<server>")
    parser.add_argument("--strict", action="store_true", help="Rexa's own profile: unnamed reads refused too")
    parser.add_argument("--observe", action="store_true", help="let every host through and list them")
    arguments = parser.parse_args()
    # The sandbox matches real paths: /tmp is a link.
    work = Path(tempfile.mkdtemp(prefix="try-server-", dir="/private/tmp"))
    began = time.monotonic()
    try:
        found = run(arguments, work)
        say(f"ok {arguments.server}: {found.split(': ', 1)[1]} ({found.split(':')[0]}, {time.monotonic() - began:.0f}s)")
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        say(f"FAIL {arguments.server}: {error}")
        sys.exit(1)
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    main()
