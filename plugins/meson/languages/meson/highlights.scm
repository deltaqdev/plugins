; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/meson/highlights.scm

(comment) @comment

(number) @number

(bool) @boolean

(identifier) @variable

[
  "("
  ")"
  "{"
  "}"
  "["
  "]"
] @punctuation.bracket

[
  ":"
  ","
  "."
] @punctuation.delimiter

[
  "and"
  "not"
  "or"
  "in"
] @keyword.operator

[
  "="
  "=="
  "!="
  "+"
  "/"
  "/="
  "+="
  "-="
  ">"
  ">="
] @operator

(ternaryoperator
  [
    "?"
    ":"
  ] @keyword.conditional.ternary)

[
  "if"
  "elif"
  "else"
  "endif"
] @keyword.conditional

[
  "foreach"
  "endforeach"
  (keyword_break)
  (keyword_continue)
] @keyword.repeat

(string) @string

"@" @punctuation.special

(normal_command
  command: (identifier) @function)

(pair
  key: (identifier) @property)

(escape_sequence) @escape

((identifier) @variable.builtin
  (#any-of? @variable.builtin "meson" "host_machine" "build_machine" "target_machine"))
