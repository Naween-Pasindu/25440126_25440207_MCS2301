"""Type checker for MiniLang (Task 3).

Follows the attribute grammar (Appendix A):
  - `env` (dict[str, str]) is the inherited attribute mapping identifiers to
    types ('int', 'bool', or 'int -> int'). It is never mutated in place.
  - The returned string is the synthesised attribute (the expression's type).

Variant: d1=6, d2=7
  - Modulo '%'       : int x int -> int
  - Built-in max(a,b): int x int -> int
"""
from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not, Num, Var
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"

ARITH_OPS = {"+", "-", "*", "/", "^", "%"}
CMP_OPS = {"<", "=="}
BOOL_OPS = {"and", "or"}


def type_of(node: Node, env: dict[str, str]) -> str:
    match node:
        case Num():
            return INT

        case Bool():
            return BOOL

        case Var(name):
            if name not in env:
                raise TypeCheckError(f"undeclared variable '{name}'")
            t = env[name]
            if t == FUN:
                raise TypeCheckError(
                    f"function '{name}' cannot be used as a value without calling it"
                )
            return t

        case BinOp(op, left, right):
            lt = type_of(left, env)
            rt = type_of(right, env)
            if op in ARITH_OPS:
                if lt != INT or rt != INT:
                    raise TypeCheckError(
                        f"operator '{op}' expects int operands, got {lt} and {rt}"
                    )
                return INT
            if op in CMP_OPS:
                if lt != INT or rt != INT:
                    raise TypeCheckError(
                        f"operator '{op}' expects int operands, got {lt} and {rt}"
                    )
                return BOOL
            if op in BOOL_OPS:
                if lt != BOOL or rt != BOOL:
                    raise TypeCheckError(
                        f"operator '{op}' expects bool operands, got {lt} and {rt}"
                    )
                return BOOL
            raise TypeCheckError(f"unknown binary operator '{op}'")

        case Not(expr):
            t = type_of(expr, env)
            if t != BOOL:
                raise TypeCheckError(
                    f"operator 'not' expects a bool operand, got {t}"
                )
            return BOOL

        case Max(left, right):
            lt = type_of(left, env)
            rt = type_of(right, env)
            if lt != INT or rt != INT:
                raise TypeCheckError(
                    f"max expects int arguments, got {lt} and {rt}"
                )
            return INT

        case If(cond, then_branch, else_branch):
            ct = type_of(cond, env)
            if ct != BOOL:
                raise TypeCheckError(
                    f"if condition must be bool, got {ct}"
                )
            tt = type_of(then_branch, env)
            et = type_of(else_branch, env)
            if tt != et:
                raise TypeCheckError(
                    f"if branches have different types: {tt} and {et}"
                )
            return tt

        case Let(name, value, body):
            vt = type_of(value, env)
            return type_of(body, {**env, name: vt})

        case FunDef(name, param, body, rest):
            # Functions are non-recursive: body does NOT see `name`.
            body_type = type_of(body, {**env, param: INT})
            if body_type != INT:
                raise TypeCheckError(
                    f"function '{name}' must return int, got {body_type}"
                )
            return type_of(rest, {**env, name: FUN})

        case Call(name, arg):
            if name not in env:
                raise TypeCheckError(f"undeclared function '{name}'")
            if env[name] != FUN:
                raise TypeCheckError(f"'{name}' is not a function")
            at = type_of(arg, env)
            if at != INT:
                raise TypeCheckError(
                    f"function '{name}' expects an int argument, got {at}"
                )
            return INT

        case _:
            raise TypeCheckError(f"unsupported AST node: {type(node).__name__}")


def check(node: Node) -> str:
    return type_of(node, {})
