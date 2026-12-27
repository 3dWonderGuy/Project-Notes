"""The calculator itself. It knows nothing about screens or keys."""
import re

import sympy as sp

from .parser import CONSTANTS, FUNCTIONS, CalcError, parse, tokenize
from .steps import derivative_steps, integral_step_list, show


class Calculator:
    def __init__(self):
        self.variables = {}
        self.steps = []
        self.commands = {
            "d": self._derivative,
            "integral": self._integral,
            "limit": self._limit,
            "solve": self._solve,
            "factor": self._one(sp.factor),
            "expand": self._one(sp.expand),
            "simplify": self._one(sp.simplify),
            "approx": self._one(sp.N),
        }

    def evaluate(self, text):
        self.steps = []
        name = None
        tokens = tokenize(text)
        if len(tokens) > 2 and tokens[0][0] == "name" and tokens[1] == ("op", ":="):
            name = tokens[0][1]
            if name in CONSTANTS or name in FUNCTIONS or name in self.commands:
                raise CalcError(f"'{name}' is a built-in name")
            text = text.split(":=", 1)[1]
        value = parse(text, self.variables, self.commands)
        if name:
            self.variables[name] = value
        answer = {"result": self._format(value), "steps": self.steps}
        if not isinstance(value, list) and value.is_number and not value.is_Integer:
            approx = show(sp.N(value, 10))
            if re.fullmatch(r"-?\d+\.\d+", approx):
                approx = approx.rstrip("0").rstrip(".")
            # Decimals typed in give a decimal answer back.
            if any(kind == "num" and "." in token for kind, token in tokens):
                answer["result"] = approx
            else:
                answer["approx"] = approx
        return answer

    def sample(self, text, low, high, count=600):
        """Points of y = f(x) for graphing. Gaps are returned as None."""
        x = sp.Symbol("x")
        variables = {k: v for k, v in self.variables.items() if k != "x"}
        expr = parse(text, variables, self.commands)
        if not isinstance(expr, sp.Expr) or expr.free_symbols - {x}:
            raise CalcError("A graph needs a formula in x only")
        if not high > low:
            raise CalcError("Invalid graph window")
        function = sp.lambdify(x, expr, "math")
        points = []
        for n in range(count + 1):
            at = low + (high - low) * n / count
            try:
                y = float(function(at))
                points.append(y if abs(y) < 1e12 else None)
            except (ValueError, TypeError, ZeroDivisionError, OverflowError, NameError):
                points.append(None)
        return points

    def _format(self, value):
        if isinstance(value, list):
            return ", ".join(show(v) for v in value) if value else "no solution"
        return show(value)

    def _one(self, function):
        def command(args):
            if len(args) != 1:
                raise CalcError("Expected one argument")
            return function(args[0])
        return command

    def _variable(self, args, index, expr):
        if len(args) > index:
            var = args[index]
        else:
            free = sorted(expr.free_symbols, key=str)
            x = sp.Symbol("x")
            var = x if x in free or not free else free[0]
        if not isinstance(var, sp.Symbol):
            raise CalcError("That is not a variable (was it stored with := ?)")
        return var

    def _derivative(self, args):
        if len(args) > 2:
            raise CalcError("Use d(f) or d(f, x)")
        var = self._variable(args, 1, args[0])
        self.steps += derivative_steps(args[0], var)
        return sp.diff(args[0], var)

    def _integral(self, args):
        if len(args) not in (1, 2, 4):
            raise CalcError("Use integral(f), integral(f, x) or integral(f, x, a, b)")
        f = args[0]
        var = self._variable(args, 1, f)
        self.steps += integral_step_list(f, var)
        if len(args) == 4:
            a, b = args[2:]
            self.steps.append(f"Evaluate between {var} = {show(a)} and {var} = {show(b)}")
            return sp.integrate(f, (var, a, b))
        result = sp.integrate(f, var)
        return result if result.has(sp.Integral) else result + sp.Symbol("C")

    def _limit(self, args):
        if len(args) != 3:
            raise CalcError("Use limit(f, x, a)")
        f, var, point = args
        if not isinstance(var, sp.Symbol):
            raise CalcError("The second argument must be a variable")
        if point in (sp.oo, -sp.oo):
            return sp.limit(f, var, point)
        left = sp.limit(f, var, point, "-")
        right = sp.limit(f, var, point, "+")
        if left != right:
            raise CalcError(f"Limit does not exist: left is {show(left)}, right is {show(right)}")
        return right

    def _solve(self, args):
        if len(args) > 2:
            raise CalcError("Use solve(equation, x)")
        var = self._variable(args, 1, args[0])
        return list(sp.solve(args[0], var))
