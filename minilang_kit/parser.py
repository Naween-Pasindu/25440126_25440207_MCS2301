"""Recursive-descent parser for MiniLang (Task 2) - TO BE WRITTEN.

The helper methods below handle the token stream and produce parse errors
in the required format. Write one parse_... method per nonterminal of your
grammar (grammar.ebnf), and rewrite left-recursive rules as loops
(left-associative) or right recursion (right-associative).
"""
from .ast_nodes import *
from .errors import ParseError
from .lexer import Token, tokenize


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        self.expect("EOF")          # the whole input must be one expression
        return node

    def parse_expr(self) -> Node:
        # TODO: implement your grammar, starting from the lowest-precedence
        # level (let / if / fun, then or, and, not, comparison, ...).
        raise NotImplementedError("parser not implemented yet")

    def parse_add(self) -> Node:
        left = self.parse_mul()
        while self.check("OP", "+") or self.check("OP", "-"):
            op = self.advance().value
            right = self.parse_mul()
            left = BinOp(op, left, right)
        return left

    def parse_mul(self) -> Node:
        left = self.parse_pow()
        while self.check("OP", "*") or self.check("OP", "/") or self.check("OP", "%"):
            op = self.advance().value
            right = self.parse_pow()
            left = BinOp(op, left, right)
        return left

    def parse_pow(self) -> Node:
        # Right-associative because d1 = 6 is even.
        left = self.parse_primary()
        if self.match("OP", "^"):
            right = self.parse_pow()
            return BinOp("^", left, right)
        return left

    def parse_primary(self) -> Node:
        tok = self.peek()

        if self.match("INT"):
            return Num(int(tok.value))

        if self.match("KEYWORD", "true"):
            return Bool(True)

        if self.match("KEYWORD", "false"):
            return Bool(False)

        if self.match("KEYWORD", "max"):
            self.expect("OP", "(")
            left = self.parse_expr()
            self.expect("OP", ",")
            right = self.parse_expr()
            self.expect("OP", ")")
            return Max(left, right)

        if self.match("IDENT"):
            name = tok.value
            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(name, arg)
            return Var(name)

        if self.match("OP", "("):
            expr = self.parse_expr()
            self.expect("OP", ")")
            return expr

        raise ParseError(tok.line, tok.col, "an expression")

def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
