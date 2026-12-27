"""Turns calculator input into SymPy objects without ever calling eval()."""
import re

import sympy as sp

MAX_LENGTH = 500
MAX_DIGITS = 2000

TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(:=|<=|>=|\*\*|[-+*/^!(),=<>]))")

CONSTANTS = {"pi": sp.pi, "e": sp.E, "i": sp.I, "inf": sp.oo, "oo": sp.oo}

FUNCTIONS = {
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "sec": sp.sec, "csc": sp.csc, "cot": sp.cot,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "ln": sp.log, "log": lambda x, b=10: sp.log(x, b),
    "exp": sp.exp, "sqrt": sp.sqrt, "abs": sp.Abs,
}


class CalcError(ValueError):
    pass


def tokenize(text):
    if len(text) > MAX_LENGTH:
        raise CalcError("Input is too long")
    text = text.strip()
    tokens, pos = [], 0
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            raise CalcError(f"Unexpected character: {text[pos:].strip()[0]}")
        number, name, op = match.groups()
        if number:
            tokens.append(("num", number))
        elif name:
            tokens.append(("name", name))
        else:
            tokens.append(("op", "^" if op == "**" else op))
        pos = match.end()
    return tokens


class Parser:
    def __init__(self, text, variables=None, commands=None):
        self.tokens = tokenize(text)
        self.pos = 0
        self.variables = variables or {}
        self.commands = commands or {}

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def take(self, op=None):
        token = self.peek()
        if op is not None and token != ("op", op):
            raise CalcError(f"Expected '{op}'")
        if token[0] is None:
            raise CalcError("Input ended too soon")
        self.pos += 1
        return token

    def parse(self):
        result = self.relation()
        if self.peek()[0] is not None:
            raise CalcError(f"Unexpected '{self.peek()[1]}'")
        return result

    def relation(self):
        left = self.sum()
        kind, value = self.peek()
        builders = {"=": sp.Eq, "<": sp.Lt, ">": sp.Gt, "<=": sp.Le, ">=": sp.Ge}
        if kind == "op" and value in builders:
            self.take()
            return builders[value](left, self.sum())
        return left

    def sum(self):
        value = self.product()
        while self.peek() in (("op", "+"), ("op", "-")):
            if self.take()[1] == "+":
                value = value + self.product()
            else:
                value = value - self.product()
        return value

    def product(self):
        value = self.signed()
        while True:
            kind, token = self.peek()
            if (kind, token) == ("op", "*"):
                self.take()
                value = value * self.signed()
            elif (kind, token) == ("op", "/"):
                self.take()
                value = value / self.signed()
            elif kind in ("num", "name") or token == "(":
                value = value * self.signed()  # implicit: 2x, 3(x+1)
            else:
                return value

    def signed(self):
        if self.peek() == ("op", "-"):
            self.take()
            return -self.signed()
        if self.peek() == ("op", "+"):
            self.take()
            return self.signed()
        return self.power()

    def power(self):
        base = self.postfix()
        if self.peek() == ("op", "^"):
            self.take()
            exponent = self.signed()
            check_power(base, exponent)
            return base ** exponent
        return base

    def postfix(self):
        value = self.atom()
        while self.peek() == ("op", "!"):
            self.take()
            if value.is_number and value > 1000:
                raise CalcError("Factorial is too large")
            value = sp.factorial(value)
        return value

    def arguments(self):
        self.take("(")
        args = [self.relation()]
        while self.peek() == ("op", ","):
            self.take()
            args.append(self.relation())
        self.take(")")
        return args

    def atom(self):
        kind, value = self.take()
        if kind == "num":
            if len(value) > MAX_DIGITS:
                raise CalcError("Number is too long")
            return sp.Rational(value) if "." in value else sp.Integer(value)
        if kind == "name":
            if self.peek() == ("op", "("):
                if value in self.commands:
                    return self.commands[value](self.arguments())
                if value in FUNCTIONS:
                    args = self.arguments()
                    try:
                        return FUNCTIONS[value](*args)
                    except TypeError:
                        raise CalcError(f"Wrong number of arguments for {value}")
            if value in CONSTANTS:
                return CONSTANTS[value]
            if value in self.variables:
                return self.variables[value]
            return sp.Symbol(value)
        if value == "(":
            inner = self.relation()
            self.take(")")
            return inner
        raise CalcError(f"Unexpected '{value}'")


def check_power(base, exponent):
    """Refuses powers such as 9^9^9 that would freeze the calculator."""
    if base.is_number and exponent.is_number and base not in (0, 1, -1):
        if abs(sp.N(exponent)) * max(1, abs(sp.N(sp.log(abs(base) + 1, 10)))) > MAX_DIGITS:
            raise CalcError("Result is too large")


def parse(text, variables=None, commands=None):
    try:
        return Parser(text, variables, commands).parse()
    except TypeError as error:
        raise CalcError(f"Cannot calculate that: {error}")
