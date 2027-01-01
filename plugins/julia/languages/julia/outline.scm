; Modules, types, functions and macros.
(module_definition name: (identifier) @name) @item
(struct_definition (type_head (identifier) @name)) @item
(struct_definition (type_head (parametrized_type_expression . (identifier) @name))) @item
(abstract_definition (type_head (identifier) @name)) @item
(function_definition (signature (call_expression . (identifier) @name))) @item
(function_definition (signature (typed_expression (call_expression . (identifier) @name)))) @item
(function_definition (signature (where_expression (call_expression . (identifier) @name)))) @item
(macro_definition (signature (call_expression . (identifier) @name))) @item
(assignment . (call_expression . (identifier) @name)) @item
