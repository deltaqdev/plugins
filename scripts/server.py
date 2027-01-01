#!/usr/bin/env python3
"""Print a server's download blocks for plugin.toml from Mason's registry.

Each file is downloaded, hashed and looked into. The registry (Apache-2.0,
github.com/mason-org/mason-registry) only says where the files are.
"""

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

REGISTRY = "https://github.com/mason-org/mason-registry/releases/latest/download/registry.json.zip"
PLATFORMS = {"darwin-aarch64": "darwin_arm64", "darwin-x86_64": "darwin_x64"}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "rexa-plugins"})
    with urllib.request.urlopen(request) as response:
        return response.read()


def registry(path):
    if path:
        return json.loads(Path(path).read_text())
    with zipfile.ZipFile(io.BytesIO(fetch(REGISTRY))) as archive:
        return json.loads(archive.read("registry.json"))


def render(template, values):
    def one(found):
        name, _, filtered = (part.strip() for part in found.group(1).partition("|"))
        value = values[name]
        prefix = re.fullmatch(r'strip_prefix\s+"(.*)"', filtered)
        return value.removeprefix(prefix.group(1)) if prefix else value

    return re.sub(r"\{\{(.*?)\}\}", one, template)


def files_of(package, version):
    """For each platform: the url to download and the program inside it."""
    purl, source = package["source"]["id"], package["source"]
    values = {"version": version}
    entries = source.get("asset") or source.get("download")
    if not entries:
        sys.exit(f"server: {purl} has no download, only a package manager builds it")
    entries = entries if isinstance(entries, list) else [entries]
    out = {}
    for platform, target in PLATFORMS.items():
        for entry in entries:
            targets = entry.get("target", [])
            targets = targets if isinstance(targets, list) else [targets]
            if targets and not {target, "darwin", "unix"} & set(targets):
                continue
            binary = entry.get("bin")
            if isinstance(binary, dict):
                binary = binary.get("lsp") or next(iter(binary.values()))
            if "files" in entry:
                url = render(next(iter(entry["files"].values())), values)
                folder = ""
            else:
                name = entry["file"]
                name = name[0] if isinstance(name, list) else name
                name, _, folder = render(name, values).partition(":")
                repository = purl.split("@")[0].removeprefix("pkg:github/")
                url = f"https://github.com/{repository}/releases/download/{version}/{name}"
            binary = render(binary, values) if binary else url.rsplit("/", 1)[1]
            binary = binary.removeprefix("exec:")
            # The registry unpacks into `folder`; Rexa unpacks where the archive says.
            out[platform] = (url, binary.removeprefix(folder) if folder else binary)
            break
    return out


def inspect(url, data, binary):
    """(kind, binary): how Rexa unpacks the download and what it runs."""
    name = url.rsplit("/", 1)[1]
    if re.search(r"\.(zip|sit|vsix|tar|tar\.gz|tgz|tar\.xz|tar\.bz2)$", name):
        with tempfile.NamedTemporaryFile() as file:
            file.write(data)
            file.flush()
            listed = subprocess.run(
                ["tar", "-tf", file.name], check=True, capture_output=True, text=True
            ).stdout.splitlines()
        paths = [path.removeprefix("./") for path in listed]
        if binary not in paths:
            near = [path for path in paths if Path(path).name == Path(binary).name]
            if len(near) != 1:
                sys.exit(f"server: {name} has no {binary}; candidates: {near or paths[:20]}")
            binary = near[0]
        return "archive", binary
    if name.endswith(".gz"):
        return "gzip", Path(binary).name.removesuffix(".gz")
    return "file", Path(binary).name


def registry_files(arguments):
    packages = {entry["name"]: entry for entry in registry(arguments.registry)}
    package = packages.get(arguments.package) or sys.exit(
        f"server: Mason has no {arguments.package}"
    )
    purl = package["source"]["id"]
    version = arguments.version or urllib.parse.unquote(purl.split("?")[0].rsplit("@", 1)[1])
    files = files_of(package, version)
    if not files:
        sys.exit(f"server: {arguments.package} has no macOS build")
    print(f"# {purl.split('@')[0]} {version}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", nargs="?", help="a Mason package, such as clangd")
    parser.add_argument(
        "--url", action="append", default=[], metavar="PLATFORM=URL",
        help="instead of a package, for a release Mason has no file of",
    )
    parser.add_argument("--binary", help="with --url, the program in the download")
    parser.add_argument("--version", help="instead of the registry's")
    parser.add_argument("--registry", help="a registry.json already downloaded")
    arguments = parser.parse_args()
    if arguments.url:
        files = {key: (url, arguments.binary) for key, url in (pair.split("=", 1) for pair in arguments.url)}
    else:
        files = registry_files(arguments)
    for platform, (url, binary) in files.items():
        data = fetch(url)
        kind, binary = inspect(url, data, binary)
        print(f"[language_server.download.{platform}]")
        print(f'url = "{url}"')
        print(f'sha256 = "{hashlib.sha256(data).hexdigest()}"')
        if kind != "archive":
            print(f'kind = "{kind}"')
        print(f'binary = "{binary}"\n')


if __name__ == "__main__":
    main()
