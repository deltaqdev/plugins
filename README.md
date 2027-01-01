# Rexa plugins

The official plugins for [Rexa](https://rexa.sh): themes, languages and language servers. A plugin
is a folder with a `plugin.toml`. It is data: nothing in it runs in Rexa, and a language server it
brings runs in a sandbox that names what it may reach.

## Plugins

### Themes

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Ayu](plugins/ayu) | `rexa.ayu` | Ayu dark, mirage and light |
| [Catppuccin](plugins/catppuccin) | `rexa.catppuccin` | The four Catppuccin flavors |
| [Dracula](plugins/dracula) | `rexa.dracula` | Dracula and its light theme, Alucard |
| [Everforest](plugins/everforest) | `rexa.everforest` | Everforest dark and light, medium contrast |
| [GitHub](plugins/github) | `rexa.github` | GitHub's light, dark, dimmed and high contrast themes |
| [Gruvbox](plugins/gruvbox) | `rexa.gruvbox` | Gruvbox dark and light, in medium, hard and soft contrast |
| [Kanagawa](plugins/kanagawa) | `rexa.kanagawa` | Kanagawa Wave, Dragon and Lotus |
| [Night Owl](plugins/night-owl) | `rexa.night-owl` | Night Owl and Light Owl |
| [Nightfox](plugins/nightfox) | `rexa.nightfox` | The seven fox themes, five dark and two light |
| [Nord](plugins/nord) | `rexa.nord` | The Nord arctic color theme |
| [One Dark Pro](plugins/one-dark-pro) | `rexa.one-dark-pro` | One Dark Pro, with One Light as its light theme |
| [Rosé Pine](plugins/rose-pine) | `rexa.rose-pine` | Rosé Pine, Moon and Dawn |
| [Snazzy](plugins/snazzy) | `rexa.snazzy` | The elegant Snazzy theme with bright colors |
| [Solarized](plugins/solarized) | `rexa.solarized` | Solarized dark and light |
| [Tokyo Night](plugins/tokyo-night) | `rexa.tokyo-night` | Tokyo Night in its night, storm, moon and day styles |

### Languages

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Clojure](plugins/clojure) | `rexa.clojure` | Clojure highlighting and outline, with clojure-lsp |
| [CSV](plugins/csv) | `rexa.csv` | CSV and TSV highlighting, a color for each column |
| [Elm](plugins/elm) | `rexa.elm` | Elm highlighting and outline |
| [Erlang](plugins/erlang) | `rexa.erlang` | Erlang highlighting and outline, with the Erlang Language Platform server |
| [Fish](plugins/fish) | `rexa.fish` | Fish shell highlighting and outline |
| [GDScript](plugins/gdscript) | `rexa.gdscript` | Godot's GDScript highlighting and outline |
| [Gleam](plugins/gleam) | `rexa.gleam` | Gleam highlighting and outline, with the language server in the gleam compiler |
| [GLSL](plugins/glsl) | `rexa.glsl` | GLSL shader highlighting and outline |
| [Groovy](plugins/groovy) | `rexa.groovy` | Groovy highlighting and outline, for Gradle and Jenkins files too |
| [Go templates](plugins/helm) | `rexa.helm` | Go template and Helm chart template highlighting, with helm-ls |
| [INI](plugins/ini) | `rexa.ini` | INI highlighting and outline, for .editorconfig and similar files too |
| [Jinja](plugins/jinja) | `rexa.jinja` | Jinja and Twig template highlighting and outline |
| [JSON5](plugins/json5) | `rexa.json5` | JSON5 highlighting and outline |
| [Julia](plugins/julia) | `rexa.julia` | Julia highlighting and outline |
| [Just](plugins/just) | `rexa.just` | justfile highlighting and outline, with just-lsp |
| [LaTeX](plugins/latex) | `rexa.latex` | LaTeX and BibTeX highlighting and outline |
| [Mermaid](plugins/mermaid) | `rexa.mermaid` | Mermaid diagram highlighting and outline |
| [Meson](plugins/meson) | `rexa.meson` | Meson build file highlighting and outline |
| [nginx](plugins/nginx) | `rexa.nginx` | nginx configuration highlighting and outline |
| [Nushell](plugins/nushell) | `rexa.nushell` | Nushell highlighting and outline, with the language server built into nu |
| [Odin](plugins/odin) | `rexa.odin` | Odin highlighting and outline, with the Odin Language Server |
| [Perl](plugins/perl) | `rexa.perl` | Perl highlighting and outline |
| [PowerShell](plugins/powershell) | `rexa.powershell` | PowerShell highlighting and outline |
| [R](plugins/r) | `rexa.r` | R highlighting and outline |
| [SCSS](plugins/scss) | `rexa.scss` | SCSS highlighting and outline |
| [Solidity](plugins/solidity) | `rexa.solidity` | Solidity highlighting and outline |
| [Desktop and systemd units](plugins/systemd) | `rexa.systemd` | Highlighting and outline for .desktop files and systemd units, with systemd-lsp |
| [Typst](plugins/typst) | `rexa.typst` | Typst highlighting, outline and the Tinymist language server |
| [WGSL](plugins/wgsl) | `rexa.wgsl` | WGSL shader highlighting and outline, with wgsl-analyzer |

### Language servers

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Astro](plugins/astro) | `rexa.astro` | Astro components: errors, completion and hover, and .astro imports in TypeScript |
| [Bash](plugins/bash) | `rexa.bash` | Shell script completion, hover and go to definition; ShellCheck's warnings when it is on PATH |
| [CMake](plugins/cmake) | `rexa.cmake` | CMake errors, completion and formatting with neocmakelsp |
| [C and C++](plugins/cpp) | `rexa.cpp` | C and C++ errors, completion and navigation with clangd |
| [CSS](plugins/css) | `rexa.css` | CSS and SCSS errors, completion and hover |
| [Docker](plugins/docker) | `rexa.docker` | Dockerfile errors, completion and hover |
| [Emmet](plugins/emmet) | `rexa.emmet` | Emmet abbreviations as completions in HTML, CSS and JSX |
| [ESLint](plugins/eslint) | `rexa.eslint` | The project's own ESLint rules as you type |
| [GraphQL](plugins/graphql) | `rexa.graphql` | GraphQL errors, completion and hover in a project with a GraphQL config |
| [HTML](plugins/html) | `rexa.html` | HTML completion, hover and formatting, with the CSS and JavaScript inside |
| [Java](plugins/java) | `rexa.java` | Java errors, completion and go to definition for Maven and Gradle projects, with Lombok, by Eclipse JDT LS |
| [JSON](plugins/json) | `rexa.json` | JSON errors, completion and hover from the schema a file names |
| [Lua](plugins/lua) | `rexa.lua` | Lua warnings, completion and hover |
| [Markdown](plugins/markdown) | `rexa.markdown` | Markdown links, headings and references: completion, navigation and broken-link errors with Marksman |
| [PHP](plugins/php) | `rexa.php` | PHP errors, completion and navigation with Intelephense, which is downloaded from npm under its own license; premium features need the author's key |
| [Prisma](plugins/prisma) | `rexa.prisma` | Prisma schema errors, completion and formatting |
| [Protocol Buffers](plugins/proto) | `rexa.proto` | Protocol Buffers errors, completion and navigation with Buf |
| [Python](plugins/python) | `rexa.python` | Python type errors, completion and navigation with Pyright |
| [Ruff](plugins/ruff) | `rexa.ruff` | Python lint warnings and formatting with Ruff |
| [Rust](plugins/rust) | `rexa.rust` | rust-analyzer in a sandbox: a project's build scripts and macros cannot open the rest of your files, and can reach only crates.io |
| [Svelte](plugins/svelte) | `rexa.svelte` | Svelte components: errors, completion and hover, and .svelte imports in TypeScript |
| [Tailwind CSS](plugins/tailwind) | `rexa.tailwind` | Tailwind CSS class completion, hover and warnings |
| [Terraform](plugins/terraform) | `rexa.terraform` | Terraform errors, completion and hover |
| [TOML](plugins/toml) | `rexa.toml` | TOML errors, completion and formatting with Tombi, using the schemas it carries and those a file names beside it |
| [TypeScript](plugins/typescript) | `rexa.typescript` | TypeScript and JavaScript errors, completion and navigation, with the project's own TypeScript when it has one |
| [Vue](plugins/vue) | `rexa.vue` | Vue single-file components: template, style and TypeScript checks |
| [YAML](plugins/yaml) | `rexa.yaml` | YAML errors, completion and hover, checked against SchemaStore schemas |
| [Zig](plugins/zig) | `rexa.zig` | Zig errors, completion and navigation with ZLS; the standard library needs Zig on PATH |

## Use one

Plugins need a Rexa newer than 0.9.2, on macOS.

```sh
rexa plugin install rexa.typst     # by name, from this repository's index
```

From a checkout:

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
- **A language from nvim-treesitter:** add it to `scripts/languages.toml`, run `scripts/language.py`, then
  `scripts/check-language.py plugins/<name>`.
- **A theme:** put its palette and roles in `scripts/themes/<name>.json` and run `scripts/theme.py`.
- **npm server:** exact versions in `servers/<server>/package.json`, then `scripts/npm-lock.sh`.
- **Language server:** pin the release and its SHA-256, and open as little of the sandbox as it needs.
  A host where anyone can receive data, such as `github.com`, is refused.

- **A server's sample:** `samples/<server>/` with an `expect.json` that shows it understood the file.
  `scripts/try-server.py --strict` runs it outside Rexa.

Version every change: a published version never changes. After merging, run `scripts/index.py` and commit
`index.json`: Rexa installs from it.

## Licenses

Rexa's own work is [Apache-2.0](LICENSE). A plugin that builds on another project carries that
project's license beside it.
