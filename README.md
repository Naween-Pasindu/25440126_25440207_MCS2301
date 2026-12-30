# MiniLang — MCS2301 Group Assignment

An implementation of MiniLang for the MCS2301 Principles of Programming
Languages group assignment.

## Group members

| Name | Index number |
|---|---:|
| A.C. Ranasinghe | 25440126 |
| H.T.N.P. Lakshan | 25440207 |

## Variant

- `d1 = 6` (last digit of the smaller index number): `^` is right-associative.
- `d2 = 7` (last digit of the larger index number): built-in `max(e1, e2)`.
- Construct A: modulo `%`, at the same precedence and associativity as `*` and `/`.
- Construct B: `max(e1, e2)`, with type `int × int → int`.

## Requirements

- Python 3.10 or later
- Python standard library only

## Project files

| Path | Purpose |
|---|---|
| `minilang.py` | Command-line entry point: `ast`, `check`, and `run` |
| `minilang_kit/lexer.py` | Lexer and token locations |
| `minilang_kit/ast_nodes.py` | AST node definitions and S-expression output |
| `minilang_kit/parser.py` | Hand-written recursive-descent parser |
| `minilang_kit/typechecker.py` | Attribute-grammar type checker |
| `minilang_kit/interpreter.py` | Interpreter with static and dynamic scoping |
| `minilang_kit/errors.py` | Parse, type-check, and runtime error types |
| `variant.txt` | Variant digits, one per line |
| `grammar.ebnf` | MiniLang grammar |
| `parse_tree.txt` | Parse trees for the three Task 1 test sentences |
| `tests/public/` | Five public test programs |
| `tests/private/` | Group test programs |
| `run_tests.py` | Test runner; also generates `results.txt` |
| `results.txt` | Actual output from the test runner |

## Commands

Run all public and group tests and regenerate `results.txt`:

```powershell
python run_tests.py
```

Run one test folder:

```powershell
python run_tests.py tests\public
python run_tests.py tests\private
```

Run the CLI directly:

```powershell
python minilang.py ast tests\private\01_scope_offset.ml
python minilang.py check tests\private\01_scope_offset.ml
python minilang.py run tests\private\01_scope_offset.ml --scope=static
python minilang.py run tests\private\01_scope_offset.ml --scope=dynamic
```

The same CLI commands apply to other `.ml` files. Use `ast` for parse-error
tests; use `ast` and `check` for type-error tests. For programs that type-check,
use `ast`, `check`, and `run` with both scope modes as applicable. The test
runner reads the `# expect` comments in each program and records the exact
commands and actual outputs in `results.txt`.

## Group test programs

| File | Purpose |
|---|---|
| `tests/private/01_scope_offset.ml` | Original static-versus-dynamic scoping test |
| `tests/private/02_scope_multiplier.ml` | Second original static-versus-dynamic scoping test |
| `tests/private/03_type_error.ml` | If-expression branches with different types |
| `tests/private/04_parse_error.ml` | Let expression missing `in` |
| `tests/private/05_runtime_error.ml` | Division by zero |

Test expectations are documented as comments at the top of each `.ml` file.
