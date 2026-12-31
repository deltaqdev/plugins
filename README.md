# Rexa plugins

The official plugins for [Rexa](https://rexa.sh): themes, languages and language servers. A plugin
is a folder with a `plugin.toml`. It is data: nothing in it runs in Rexa, and a language server it
brings runs in a sandbox that names what it may reach.

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Catppuccin](plugins/catppuccin) | `rexa.catppuccin` | The four flavors |
| [Rust](plugins/rust) | `rexa.rust` | rust-analyzer in a sandbox |
| [Typst](plugins/typst) | `rexa.typst` | Highlighting, outline, Tinymist |

## Try one from a checkout

Plugins need a Rexa newer than 0.9.2, on macOS.

```sh
rexa plugin check plugins/typst
rexa plugin link plugins/typst
```

A plugin's language server stays off until you enable it. `rexa plugin check` prints everything its
sandbox opens.

## Add or change one

- **Theme:** state the colors you know, by Rexa's token names. The rest follow. Port a palette from
  its own project, not from another editor's version, and keep its license file in the plugin.
- **Language:** put `sample.<extension>` and `sample.json` beside the queries: which word takes which
  color, and what the outline lists. Rexa's own test of this repo (`plugins_of_a_checkout`) reads them.
- **Grammar:** state the repository and commit in `plugin.toml`, then run
  `scripts/build-grammar.sh plugins/<name>`. It builds the `.wasm` and writes its hash; CI builds it
  again and compares the bytes.
- **Language server:** pin the release and its SHA-256, and open as little of the sandbox as it needs.
  A host where anyone can receive data, such as `github.com`, is refused.

Version every change: a published version never changes.

## Licenses

Rexa's own work is [Apache-2.0](LICENSE). A plugin that builds on another project carries that
project's license beside it.
