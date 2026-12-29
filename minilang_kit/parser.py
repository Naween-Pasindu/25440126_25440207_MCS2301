"""Recursive-descent parser for MiniLang (Task 2).

Variant: d1=6, d2=7
  - '^' is right-associative (handled with right recursion).
  - Extra construct A: modulo '%' (same level & left-associativity as '*' '/').
  - Extra construct B: built-in max(e1, e2).

Left-recursive rules rewritten as loops (iteration):
  - OrExpr  ::= OrExpr "or" AndExpr           ->  AndExpr ("or" AndExpr)*
  - AndExpr ::= AndExpr "and" NotExpr         ->  NotExpr ("and" NotExpr)*
  - AddExpr ::= AddExpr ("+" | "-") MulExpr   ->  MulExpr (("+" | "-") MulExpr)*
  - MulExpr ::= MulExpr ("*" | "/" | "%") PowExpr
                                              ->  PowExpr (("*" | "/" | "%") PowExpr)*
"""
from .ast_nodes import BinOp, Bool, Call, FunDef, If, Let, Max, Node, Not, Num, Var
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
        if self.match("KEYWORD", "let"):
            if self.match("KEYWORD", "fun"):
                name = self.expect("IDENT").value
                self.expect("OP", "(")
                param = self.expect("IDENT").value
                self.expect("OP", ")")
                self.expect("OP", "=")
                body = self.parse_expr()
                self.expect("KEYWORD", "in")
                rest = self.parse_expr()
                return FunDef(name, param, body, rest)
            name = self.expect("IDENT").value
            self.expect("OP", "=")
            value = self.parse_expr()
            self.expect("KEYWORD", "in")
            body = self.parse_expr()
            return Let(name, value, body)

        if self.match("KEYWORD", "if"):
            cond = self.parse_expr()
            self.expect("KEYWORD", "then")
            then_branch = self.parse_expr()
            self.expect("KEYWORD", "else")
            else_branch = self.parse_expr()
            return If(cond, then_branch, else_branch)

        return self.parse_or()

    def parse_or(self) -> Node:
        left = self.parse_and()
        while self.match("KEYWORD", "or"):
            right = self.parse_and()
            left = BinOp("or", left, right)
        return left

    def parse_and(self) -> Node:
        left = self.parse_not()
        while self.match("KEYWORD", "and"):
            right = self.parse_not()
            left = BinOp("and", left, right)
        return left

    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_cmp()

    def parse_cmp(self) -> Node:
        left = self.parse_add()
        if self.check("OP", "<") or self.check("OP", "=="):
            op = self.advance().value
            right = self.parse_add()
            return BinOp(op, left, right)
        return left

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
