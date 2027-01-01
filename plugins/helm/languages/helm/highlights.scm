; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/helm/highlights.scm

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

; For the reasoning concerning the priorities, see gotmpl highlights.
;
; Builtin functions
(function_call
  function: (identifier) @function.builtin
  (#any-of? @function.builtin
    "and" "or" "not" "eq" "ne" "lt" "le" "gt" "ge" "default" "required" "empty" "fail" "coalesce"
    "ternary" "print" "println" "printf" "trim" "trimAll" "trimPrefix" "trimSuffix" "lower" "upper"
    "title" "untitle" "repeat" "substr" "nospace" "trunc" "abbrev" "abbrevboth" "initials"
    "randAlphaNum" "randAlpha" "randNumeric" "randAscii" "wrap" "wrapWith" "contains" "hasPrefix"
    "hasSuffix" "quote" "squote" "cat" "indent" "nindent" "replace" "plural" "snakecase" "camelcase"
    "kebabcase" "swapcase" "shuffle" "toStrings" "toDecimal" "toJson" "mustToJson" "toPrettyJson"
    "mustToPrettyJson" "toRawJson" "mustToRawJson" "fromYaml" "fromJson" "fromJsonArray"
    "fromYamlArray" "toYaml" "regexMatch" "mustRegexMatch" "regexFindAll" "mustRegexFinDall"
    "regexFind" "mustRegexFind" "regexReplaceAll" "mustRegexReplaceAll" "regexReplaceAllLiteral"
    "mustRegexReplaceAllLiteral" "regexSplit" "mustRegexSplit" "sha1sum" "sha256sum" "adler32sum"
    "htpasswd" "derivePassword" "genPrivateKey" "buildCustomCert" "genCA" "genSelfSignedCert"
    "genSignedCert" "encryptAES" "decryptAES" "now" "ago" "date" "dateInZone" "duration"
    "durationRound" "unixEpoch" "dateModify" "mustDateModify" "htmlDate" "htmlDateInZone" "toDate"
    "mustToDate" "dict" "get" "set" "unset" "hasKey" "pluck" "dig" "merge" "mustMerge"
    "mergeOverwrite" "mustMergeOverwrite" "keys" "pick" "omit" "values" "deepCopy" "mustDeepCopy"
    "b64enc" "b64dec" "b32enc" "b32dec" "list" "first" "mustFirst" "rest" "mustRest" "last"
    "mustLast" "initial" "mustInitial" "append" "mustAppend" "prepend" "mustPrepend" "concat"
    "reverse" "mustReverse" "uniq" "mustUniq" "without" "mustWithout" "has" "mustHas" "compact"
    "mustCompact" "index" "slice" "mustSlice" "until" "untilStep" "seq" "add" "add1" "sub" "div"
    "mod" "mul" "max" "min" "len" "addf" "add1f" "subf" "divf" "mulf" "maxf" "minf" "floor" "ceil"
    "round" "getHostByName" "base" "dir" "clean" "ext" "isAbs" "kindOf" "kindIs" "typeOf" "typeIs"
    "typeIsLike" "deepequal" "semver" "semverCompare" "urlParse" "urlJoin" "urlquery" "lookup"
    "include"))

; {{ .Values.test }}
(selector_expression
  operand: (field
    name: (identifier) @constant.builtin
    (#any-of? @constant.builtin
      "Values" "Chart" "Release" "Capabilities" "Files" "Subcharts" "Template"))
  (field_identifier))

; {{ $.Values.test }}
(selector_expression
  operand: (variable)
  field: (field_identifier) @constant.builtin
  (#any-of? @constant.builtin
    "Values" "Chart" "Release" "Capabilities" "Files" "Subcharts" "Template"))
