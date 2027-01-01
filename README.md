# Rexa plugins

The official plugins for [Rexa](https://rexa.sh): themes, languages and language servers. A plugin
is a folder with a `plugin.toml`. It is data: nothing in it runs in Rexa, and a language server it
brings runs in a sandbox that names what it may reach.

## Plugins

### Themes

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Ayu](plugins/ayu) | `ayu` | Ayu dark, mirage and light |
| [Catppuccin](plugins/catppuccin) | `catppuccin` | The four Catppuccin flavors |
| [Dracula](plugins/dracula) | `dracula` | Dracula and its light theme, Alucard |
| [Everforest](plugins/everforest) | `everforest` | Everforest dark and light, medium contrast |
| [GitHub](plugins/github) | `github` | GitHub's light, dark, dimmed and high contrast themes |
| [Gruvbox](plugins/gruvbox) | `gruvbox` | Gruvbox dark and light, in medium, hard and soft contrast |
| [Kanagawa](plugins/kanagawa) | `kanagawa` | Kanagawa Wave, Dragon and Lotus |
| [Night Owl](plugins/night-owl) | `night-owl` | Night Owl and Light Owl |
| [Nightfox](plugins/nightfox) | `nightfox` | The seven fox themes, five dark and two light |
| [Nord](plugins/nord) | `nord` | The Nord arctic color theme |
| [One Dark Pro](plugins/one-dark-pro) | `one-dark-pro` | One Dark Pro, with One Light as its light theme |
| [Rosé Pine](plugins/rose-pine) | `rose-pine` | Rosé Pine, Moon and Dawn |
| [Snazzy](plugins/snazzy) | `snazzy` | The elegant Snazzy theme with bright colors |
| [Solarized](plugins/solarized) | `solarized` | Solarized dark and light |
| [Tokyo Night](plugins/tokyo-night) | `tokyo-night` | Tokyo Night in its night, storm, moon and day styles |

### Languages

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Clojure](plugins/clojure) | `clojure` | Clojure highlighting and outline, with clojure-lsp |
| [CSV](plugins/csv) | `csv` | CSV and TSV highlighting, a color for each column |
| [Elm](plugins/elm) | `elm` | Elm highlighting and outline |
| [Erlang](plugins/erlang) | `erlang` | Erlang highlighting and outline, with the Erlang Language Platform server |
| [Fish](plugins/fish) | `fish` | Fish shell highlighting and outline |
| [GDScript](plugins/gdscript) | `gdscript` | Godot's GDScript highlighting and outline |
| [Gleam](plugins/gleam) | `gleam` | Gleam highlighting and outline, with the language server in the gleam compiler |
| [GLSL](plugins/glsl) | `glsl` | GLSL shader highlighting and outline |
| [Groovy](plugins/groovy) | `groovy` | Groovy highlighting and outline, for Gradle and Jenkins files too |
| [Go templates](plugins/helm) | `helm` | Go template and Helm chart template highlighting, with helm-ls |
| [INI](plugins/ini) | `ini` | INI highlighting and outline, for .editorconfig and similar files too |
| [Jinja](plugins/jinja) | `jinja` | Jinja and Twig template highlighting and outline |
| [JSON5](plugins/json5) | `json5` | JSON5 highlighting and outline |
| [Julia](plugins/julia) | `julia` | Julia highlighting and outline |
| [Just](plugins/just) | `just` | justfile highlighting and outline, with just-lsp |
| [LaTeX](plugins/latex) | `latex` | LaTeX and BibTeX highlighting and outline |
| [Mermaid](plugins/mermaid) | `mermaid` | Mermaid diagram highlighting and outline |
| [Meson](plugins/meson) | `meson` | Meson build file highlighting and outline |
| [nginx](plugins/nginx) | `nginx` | nginx configuration highlighting and outline |
| [Nushell](plugins/nushell) | `nushell` | Nushell highlighting and outline, with the language server built into nu |
| [Odin](plugins/odin) | `odin` | Odin highlighting and outline, with the Odin Language Server |
| [Perl](plugins/perl) | `perl` | Perl highlighting and outline |
| [PowerShell](plugins/powershell) | `powershell` | PowerShell highlighting and outline |
| [R](plugins/r) | `r` | R highlighting and outline |
| [SCSS](plugins/scss) | `scss` | SCSS highlighting and outline |
| [Solidity](plugins/solidity) | `solidity` | Solidity highlighting and outline |
| [Desktop and systemd units](plugins/systemd) | `systemd` | Highlighting and outline for .desktop files and systemd units, with systemd-lsp |
| [Typst](plugins/typst) | `typst` | Typst highlighting, outline and the Tinymist language server |
| [WGSL](plugins/wgsl) | `wgsl` | WGSL shader highlighting and outline, with wgsl-analyzer |

### Language servers

| Plugin | Id | What it brings |
| --- | --- | --- |
| [Astro](plugins/astro) | `astro` | Astro components: errors, completion and hover, and .astro imports in TypeScript |
| [Bash](plugins/bash) | `bash` | Shell script completion, hover and go to definition; ShellCheck's warnings when it is on PATH |
| [CMake](plugins/cmake) | `cmake` | CMake errors, completion and formatting with neocmakelsp |
| [C and C++](plugins/cpp) | `cpp` | C and C++ errors, completion and navigation with clangd |
| [CSS](plugins/css) | `css` | CSS and SCSS errors, completion and hover |
| [Docker](plugins/docker) | `docker` | Dockerfile errors, completion and hover |
| [Emmet](plugins/emmet) | `emmet` | Emmet abbreviations as completions in HTML, CSS and JSX |
| [ESLint](plugins/eslint) | `eslint` | The project's own ESLint rules as you type |
| [GraphQL](plugins/graphql) | `graphql` | GraphQL errors, completion and hover in a project with a GraphQL config |
| [HTML](plugins/html) | `html` | HTML completion, hover and formatting, with the CSS and JavaScript inside |
| [Java](plugins/java) | `java` | Java errors, completion and go to definition for Maven and Gradle projects, with Lombok, by Eclipse JDT LS |
| [JSON](plugins/json) | `json` | JSON errors, completion and hover from the schema a file names |
| [Lua](plugins/lua) | `lua` | Lua warnings, completion and hover |
| [Markdown](plugins/markdown) | `markdown` | Markdown links, headings and references: completion, navigation and broken-link errors with Marksman |
| [PHP](plugins/php) | `php` | PHP errors, completion and navigation with Intelephense, which is downloaded from npm under its own license; premium features need the author's key |
| [Prisma](plugins/prisma) | `prisma` | Prisma schema errors, completion and formatting |
| [Protocol Buffers](plugins/proto) | `proto` | Protocol Buffers errors, completion and navigation with Buf |
| [Python](plugins/python) | `python` | Python type errors, completion and navigation with Pyright |
| [Ruff](plugins/ruff) | `ruff` | Python lint warnings and formatting with Ruff |
| [Rust](plugins/rust) | `rust` | rust-analyzer in a sandbox: a project's build scripts and macros cannot open the rest of your files, and can reach only crates.io |
| [Svelte](plugins/svelte) | `svelte` | Svelte components: errors, completion and hover, and .svelte imports in TypeScript |
| [Tailwind CSS](plugins/tailwind) | `tailwind` | Tailwind CSS class completion, hover and warnings |
| [Terraform](plugins/terraform) | `terraform` | Terraform errors, completion and hover |
| [TOML](plugins/toml) | `toml` | TOML errors, completion and formatting with Tombi, using the schemas it carries and those a file names beside it |
| [TypeScript](plugins/typescript) | `typescript` | TypeScript and JavaScript errors, completion and navigation, with the project's own TypeScript when it has one |
| [Vue](plugins/vue) | `vue` | Vue single-file components: template, style and TypeScript checks |
| [YAML](plugins/yaml) | `yaml` | YAML errors, completion and hover, checked against SchemaStore schemas |
| [Zig](plugins/zig) | `zig` | Zig errors, completion and navigation with ZLS; the standard library needs Zig on PATH |

## Use one

Plugins need a Rexa newer than 0.9.2, on macOS.

```sh
rexa plugin install typst          # by name, from this repository's index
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
