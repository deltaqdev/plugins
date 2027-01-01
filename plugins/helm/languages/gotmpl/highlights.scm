; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/gotmpl/highlights.scm

; Priorities of the highlight queries are raised, so that they overrule the
; often surrounding and overlapping highlights from the non-gotmpl injections.
;
; Identifiers
([
  (field)
  (field_identifier)
] @property
  )

((variable) @variable
  )

; Function calls
(function_call
  function: (identifier) @function
  )

(method_call
  method: (selector_expression
    field: (field_identifier) @function
    ))

; Builtin functions
(function_call
  function: (identifier) @function.builtin
  (#any-of? @function.builtin
    "and" "call" "html" "index" "slice" "js" "len" "not" "or" "print" "printf" "println" "urlquery"
    "eq" "ne" "lt" "ge" "gt" "ge"))

; Operators
([
  "|"
  "="
  ":="
] @operator
  )

; Delimiters
([
  "."
  ","
] @punctuation.delimiter
  )

([
  "{{"
  "}}"
  "{{-"
  "-}}"
] @punctuation.special
  )

([
  ")"
  "("
] @punctuation.bracket
  )

; Actions
(if_action
  [
    "if"
    "else"
    "end"
  ] @keyword.conditional
  )

(range_action
  [
    "range"
    "else"
    "end"
  ] @keyword.repeat
  )

(template_action
  "template" @function.builtin
  )

(block_action
  [
    "block"
    "end"
  ] @keyword.directive
  )

(define_action
  [
    "define"
    "end"
  ] @keyword.directive.define
  )

(with_action
  [
    "with"
    "else"
    "end"
  ] @keyword.conditional
  )

(continue_action
  "continue" @keyword.repeat
  )

(break_action
  "break" @keyword.repeat
  )

; Literals
([
  (interpreted_string_literal)
  (raw_string_literal)
] @string
  )

((rune_literal) @string.special.symbol
  )

((escape_sequence) @escape
  )

([
  (int_literal)
  (imaginary_literal)
] @number
  )

((float_literal) @number
  )

([
  (true)
  (false)
] @boolean
  )

((nil) @constant.builtin
  )

((comment) @comment
  )
