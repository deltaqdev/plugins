; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/json5/highlights.scm

[
  (true)
  (false)
] @boolean

(null) @constant.builtin

(string) @string

(number) @number

(comment) @comment

(member
  name: (_) @keyword)

(member
  name: (_) @property)
