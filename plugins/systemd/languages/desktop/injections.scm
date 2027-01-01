; Adapted from nvim-treesitter (Apache-2.0), commit 5cc7f4c105f890c010edd75d70537d2062517b7e: queries/desktop/injections.scm

((entry
  key: (identifier) @_exec
  value: (string) @injection.content)
  (#eq? @_exec "Exec")
  (#set! injection.language "bash"))
