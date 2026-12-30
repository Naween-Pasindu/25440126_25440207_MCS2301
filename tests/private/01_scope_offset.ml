# Original scoping test: a function reads an outer offset.
# expect ast: (let offset 2 (fun add n (+ n offset) (let offset 10 (call add 1))))
# expect check: OK
# expect static: 3
# expect dynamic: 11
let offset = 2 in
let fun add(n) = n + offset in
let offset = 10 in
add(1)
