# Original scoping test: a function reads an outer factor.
# expect ast: (let factor 4 (fun scale n (* n factor) (let factor 7 (call scale 3))))
# expect check: OK
# expect static: 12
# expect dynamic: 21
let factor = 4 in
let fun scale(n) = n * factor in
let factor = 7 in
scale(3)
