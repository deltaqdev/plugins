; Adapted from tree-sitter-typst's queries/typst/highlights.scm (MIT, see
; grammars/LICENSE-tree-sitter-typst). No rule for a plain (ident): in Rexa it
; would win over every rule that names one by where it stands, such as a call's.

(letter) @constant
(symbol) @constant

; Punctuation and operators
["(" ")" "{" "}"] @punctuation
["," ";" ".." ":" "sep"] @punctuation
"assign" @punctuation
(field "." @punctuation)
(content ["[" "]"] @punctuation)
"#" @operator
"end" @operator
(math "$" @operator)
(align) @operator
(wildcard) @operator
(sign ["+" "-"] @operator)
(add "+" @operator)
(sub "-" @operator)
(mul "*" @operator)
(div "/" @operator)
(cmp ["==" "<=" ">=" "!=" "<" ">"] @operator)
(fraction "/" @operator)
(fac "!" @operator)
(attach ["^" "_"] @operator)

; Keywords
(let "let" @keyword)
(branch ["if" "else"] @keyword)
(while "while" @keyword)
(for ["for" "in"] @keyword)
(import "import" @keyword)
(as "as" @keyword)
(include "include" @keyword)
(show "show" @keyword)
(set "set" @keyword)
(return "return" @keyword)
(flow ["break" "continue"] @keyword)
(context "context" @keyword)
(in ["in" "not"] @keyword)
(and "and" @keyword)
(or "or" @keyword)
(not "not" @keyword)

; Values
(number) @number
(string) @string
(bool) @boolean
(none) @constant.builtin
(auto) @constant.builtin
(escape) @escape
(label) @label
(ref) @label

; Names
(field field: (ident) @property)
(tagged field: (ident) @property)
(call item: (ident) @function)
(call item: (field field: (ident) @function))

; Markup
(heading) @markup.heading
(strong) @markup.bold
(emph) @markup.italic
(quote) @markup.quote
(url) @markup.link
(item "-" @markup.list)
(term ["/" ":"] @markup.list)
(shorthand) @constant.builtin
(linebreak) @constant.builtin
(raw_blck) @markup.raw
(raw_span) @markup.raw
(raw_blck lang: (ident) @label)

(comment) @comment
