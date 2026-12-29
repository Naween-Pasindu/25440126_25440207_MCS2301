"""Interpreter for MiniLang (Task 4) - TO BE WRITTEN.

scope is 'static' or 'dynamic'. Raise RuntimeErrorML(message) for run-time
errors such as division by zero.

Integer division rounds toward zero, so (0 - 7) / 2 is -3. Python's // rounds
down (-7 // 2 is -4), so do not use it directly for negative operands.
A negative exponent in ^ is a run-time error.
"""
from .ast_nodes import *
from .errors import RuntimeErrorML  # noqa: F401  (you will need it)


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
    # TODO: one case per node type. Under static scoping a function value
    # must remember its defining environment (a closure); under dynamic
    # scoping the body is evaluated in the environment at the call.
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
    raise NotImplementedError("interpreter not implemented yet")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
