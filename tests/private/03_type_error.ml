# Type error: the if branches have different types.
# expect ast: (if true 1 false)
# expect check: TYPE ERROR
if true then 1 else false
