"""Interpreter for MiniLang (Task 4).

Follows the big-step operational semantics rules (Appendix B).
  - scope == 'static' : functions capture their defining environment (closures).
  - scope == 'dynamic': function bodies evaluate in the call-site environment.
  - Environments are never mutated in place; extensions create a new dict.
  - Boolean operators 'and' and 'or' use short-circuit evaluation.

Integer arithmetic (Variant d1=6, d2=7):
  - Division '/' rounds toward zero, so (0 - 7) / 2 == -3.
    Python's // rounds toward -infinity, so we compute magnitude and sign directly.
  - Modulo '%' gives the remainder of that truncated division, with the sign of e1,
    so (0 - 7) % 2 == -1 and 7 % (0 - 2) == 1.
  - Division by zero, modulo by zero, and negative exponents raise RuntimeErrorML.
  - Built-in max(e1, e2) evaluates both arguments and returns the larger integer.
"""
from dataclasses import dataclass

from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not, Num, Var
from .errors import RuntimeErrorML


@dataclass
class Closure:
    param: str
    body: Node
    env: dict | None


def trunc_div(a: int, b: int) -> int:
    """Integer division rounding toward zero."""
    if b == 0:
        raise RuntimeErrorML("division by zero")
    q = abs(a) // abs(b)
    return -q if (a < 0) ^ (b < 0) else q


def trunc_mod(a: int, b: int) -> int:
    """Remainder of truncated integer division, keeping the sign of dividend `a`."""
    if b == 0:
        raise RuntimeErrorML("modulo by zero")
    q = abs(a) // abs(b)
    quot = -q if (a < 0) ^ (b < 0) else q
    return a - quot * b


def evaluate(node: Node, env: dict, scope: str):
    match node:
        case Num(value):
            return value

        case Bool(value):
            return value

        case Var(name):
            if name not in env:
                raise RuntimeErrorML(f"undeclared variable '{name}'")
            return env[name]

        case BinOp("and", left, right):
            lv = evaluate(left, env, scope)
            return False if not lv else evaluate(right, env, scope)

        case BinOp("or", left, right):
            lv = evaluate(left, env, scope)
            return True if lv else evaluate(right, env, scope)

        case BinOp(op, left, right):
            lv = evaluate(left, env, scope)
            rv = evaluate(right, env, scope)
            match op:
                case "+":
                    return lv + rv
                case "-":
                    return lv - rv
                case "*":
                    return lv * rv
                case "/":
                    return trunc_div(lv, rv)
                case "%":
                    return trunc_mod(lv, rv)
                case "^":
                    if rv < 0:
                        raise RuntimeErrorML("negative exponent")
                    return lv ** rv
                case "<":
                    return lv < rv
                case "==":
                    return lv == rv
                case _:
                    raise RuntimeErrorML(f"unknown binary operator '{op}'")

        case Not(expr):
            return not evaluate(expr, env, scope)

        case Max(left, right):
            lv = evaluate(left, env, scope)
            rv = evaluate(right, env, scope)
            return lv if lv >= rv else rv

        case If(cond, then_branch, else_branch):
            if evaluate(cond, env, scope):
                return evaluate(then_branch, env, scope)
            return evaluate(else_branch, env, scope)

        case Let(name, value, body):
            val = evaluate(value, env, scope)
            return evaluate(body, {**env, name: val}, scope)

        case FunDef(name, param, body, rest):
            # Capture defining env for static scoping; omit for dynamic scoping.
            # Functions are non-recursive, so `name` is not inside closure.env.
            def_env = env if scope == "static" else None
            closure = Closure(param, body, def_env)
            return evaluate(rest, {**env, name: closure}, scope)

        case Call(name, arg):
            if name not in env:
                raise RuntimeErrorML(f"undeclared function '{name}'")
            fn = env[name]
            if not isinstance(fn, Closure):
                raise RuntimeErrorML(f"'{name}' is not a function")
            arg_val = evaluate(arg, env, scope)
            base_env = fn.env if scope == "static" else env
            return evaluate(fn.body, {**base_env, fn.param: arg_val}, scope)

        case _:
            raise RuntimeErrorML(f"unsupported AST node: {type(node).__name__}")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
