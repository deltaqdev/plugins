; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/erlang/highlights.scm

((atom) @constant
  )

((_preprocessor_directive) @keyword.directive
  )

(var) @variable

(char) @string

(integer) @number

(float) @number

(comment) @comment

((comment) @comment.documentation
  (#match? @comment.documentation "^[\\%][\\%]"))

; keyword
"div" @keyword.operator

"fun" @keyword.function

; bracket
[
  "("
  ")"
  "{"
  "}"
  "["
  "]"
  "#"
] @punctuation.bracket

; Comparisons
[
  "=="
  "=:="
  "=/="
  "=<"
  ">="
  "<"
  ">"
] @operator

; .comparison
; operator
[
  ":"
  ":="
  "!"
  ; "-"
  "+"
  "="
  "|"
  "?="
] @operator

[
  ","
  "."
  ";"
  "->"
  "=>"
] @punctuation.delimiter

; conditional
[
  "receive"
  "if"
  "case"
  "of"
  "when"
  "after"
  "begin"
  "end"
  "maybe"
  "else"
] @keyword.conditional

[
  "catch"
  "try"
] @keyword.exception

((atom) @boolean
  (#any-of? @boolean "true" "false"))

; Attributes
(pp_include) @keyword.import

(pp_include_lib) @keyword.import

[
  (export_attribute)
  (export_record_attribute)
  (import_record_attribute)
] @keyword.import

(export_type_attribute) @type.definition

(behaviour_attribute) @keyword.import

(module_attribute
  (atom) @namespace) @keyword.import

(wild_attribute
  name: (attr_name
    name: _ @attribute)) @attribute

; Records
[
  (record_expr)
  (qualified_record_expr)
  (anon_record_expr)
] @type

[
  (qualified_record_field_expr)
  (anon_record_field_expr)
] @type

(qualified_record_name
  module: _ @namespace
  name: _ @type) @type

(record_field_expr
  _ @property) @type

(record_field_name
  _ @property) @type

(record_name
  "#" @type
  name: _ @type) @type

(record_decl
  name: _ @type) @type.definition

(record_field
  name: _ @property)

(record_field
  name: _ @property
  ty: _ @type)

; Type alias
(type_alias
  name: _ @type) @type.definition

(spec) @type.definition

[
  (string)
  (binary)
] @string

; expr_function_call
(call
  expr: [
    (atom)
    (remote)
    (var)
  ] @function)

(call
  (atom) @keyword.exception
  (#any-of? @keyword.exception "error" "throw" "exit"))

; Parenthesized expression: (SomeFunc)(), only highlight the parens
(call
  expr: (paren_expr
    "(" @function.call
    ")" @function.call))

; function
(external_fun) @function.call

(internal_fun
  fun: (atom) @function.call)

(function_clause
  name: (atom) @function)

(fa
  fun: (atom) @function)

; Macros
((macro_call_expr) @constant.macro
  )

; Preprocessor
(pp_define
  lhs: _ @constant.macro
  )

(export_type_attribute
  types: (fa
    fun: _ @type
    ))
