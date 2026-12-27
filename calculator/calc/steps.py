"""Worked steps for derivatives and integrals."""
import sympy as sp
from sympy.integrals.manualintegrate import integral_steps


def show(expr):
    return str(expr).replace("**", "^").replace("log(", "ln(")


def derivative_steps(expr, var):
    steps = []
    _differentiate(expr, var, steps)
    return steps


def _differentiate(f, x, steps):
    if not f.has(x):
        steps.append(f"Constant rule: d/d{x} [{show(f)}] = 0")
        return
    if f == x:
        return
    if f.is_Add:
        steps.append(f"Sum rule: differentiate each term of {show(f)}")
        for term in f.args:
            _differentiate(term, x, steps)
    elif f.is_Mul:
        constant, rest = f.as_independent(x, as_Add=False)
        if constant != 1:
            steps.append(f"Constant multiple: keep {show(constant)}, differentiate {show(rest)}")
            _differentiate(rest, x, steps)
        else:
            top, bottom = f.as_numer_denom()
            if bottom.has(x):
                steps.append(f"Quotient rule: (u'v - uv')/v^2 with u = {show(top)}, v = {show(bottom)}")
                parts = (top, bottom)
            else:
                parts = f.args
                steps.append("Product rule on factors: " + ", ".join(show(a) for a in parts))
            for part in parts:
                _differentiate(part, x, steps)
    elif f.is_Pow and not f.exp.has(x):
        steps.append(f"Power rule: bring down {show(f.exp)} and lower the power of {show(f.base)} by 1")
        if f.base != x:
            steps.append(f"Chain rule: multiply by the derivative of {show(f.base)}")
            _differentiate(f.base, x, steps)
    elif f.is_Pow:
        steps.append(f"Exponential rule (logarithmic differentiation) for {show(f)}")
        _differentiate(f.exp * sp.log(f.base), x, steps)
    elif len(f.args) == 1:
        inner = f.args[0]
        u = sp.Symbol("u")
        outer = f.func(u)
        steps.append(f"d/du [{show(outer)}] = {show(sp.diff(outer, u))}, with u = {show(inner)}")
        if inner != x:
            steps.append(f"Chain rule: multiply by the derivative of {show(inner)}")
            _differentiate(inner, x, steps)
    steps.append(f"So d/d{x} [{show(f)}] = {show(sp.diff(f, x))}")


def integral_step_list(expr, var):
    steps = []
    _walk(integral_steps(expr, var), steps)
    return steps


NAMES = {
    "ConstantRule": "Integral of a constant",
    "ConstantTimesRule": "Pull the constant out",
    "PowerRule": "Power rule",
    "AddRule": "Integrate term by term",
    "URule": "Substitution",
    "PartsRule": "Integration by parts",
    "CyclicPartsRule": "Integration by parts, repeated until the integral returns",
    "RewriteRule": "Rewrite the integrand",
    "ExpRule": "Exponential rule",
    "ReciprocalRule": "Integral of 1/x is ln|x|",
    "DontKnowRule": "No textbook rule found",
}


def _walk(rule, steps):
    name = type(rule).__name__
    label = NAMES.get(name, name.removesuffix("Rule") + " rule")
    line = f"{label}: {show(rule.integrand)} d{rule.variable}"
    if name == "URule":
        line += f"  (u = {show(rule.u_func)})"
    elif name == "PartsRule":
        line += f"  (u = {show(rule.u)}, dv = {show(rule.dv)})"
    elif name == "RewriteRule":
        line += f"  ->  {show(rule.rewritten)}"
    steps.append(line)
    for attr in ("v_step", "substep", "second_step"):
        child = getattr(rule, attr, None)
        if child is not None:
            _walk(child, steps)
    for child in getattr(rule, "substeps", []):
        _walk(child, steps)
