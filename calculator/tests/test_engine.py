import unittest

from calc.engine import Calculator
from calc.parser import CalcError


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.calc = Calculator()

    def result(self, text):
        return self.calc.evaluate(text)["result"]

    def test_arithmetic(self):
        self.assertEqual(self.result("2+3*4"), "14")
        self.assertEqual(self.result("1/3 + 1/6"), "1/2")
        self.assertEqual(self.result("-2^2"), "-4")
        self.assertEqual(self.result("5!"), "120")
        self.assertEqual(self.result("log(1000)"), "3")

    def test_decimals(self):
        self.assertEqual(self.result("1.5*3"), "4.5")
        self.assertEqual(self.calc.evaluate("1/4")["approx"], "0.25")

    def test_algebra(self):
        self.assertEqual(self.result("solve(x^2 = 9)"), "-3, 3")
        self.assertEqual(self.result("factor(x^2 - 1)"), "(x - 1)*(x + 1)")
        self.assertEqual(self.result("expand(2(x+1))"), "2*x + 2")

    def test_calculus(self):
        self.assertEqual(self.result("d(x^3)"), "3*x^2")
        self.assertEqual(self.result("integral(2x)"), "C + x^2")
        self.assertEqual(self.result("integral(x, x, 0, 2)"), "2")
        self.assertEqual(self.result("limit(sin(x)/x, x, 0)"), "1")
        with self.assertRaises(CalcError):
            self.result("limit(1/x, x, 0)")

    def test_steps(self):
        steps = self.calc.evaluate("d(sin(x^2))")["steps"]
        self.assertTrue(any("Chain rule" in s for s in steps))
        steps = self.calc.evaluate("integral(x cos(x))")["steps"]
        self.assertTrue(any("by parts" in s for s in steps))

    def test_stored_variables(self):
        self.result("a := 5")
        self.assertEqual(self.result("2a"), "10")

    def test_graph_leaves_gaps(self):
        self.assertIsNone(self.calc.sample("1/x", -1, 1, 2)[1])
        self.assertIsNone(self.calc.sample("sqrt(x)", -1, 1, 2)[0])

    def test_refuses_code_and_huge_numbers(self):
        for text in ["__import__('os')", "x.__class__", "9^9^9", "100000!"]:
            with self.assertRaises(CalcError, msg=text):
                self.result(text)


if __name__ == "__main__":
    unittest.main()
