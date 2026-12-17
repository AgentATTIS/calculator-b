"""Автоматические тесты VM, ассемблера, языка и графиков."""
import math
import tempfile
import unittest
from pathlib import Path
from emulator import CalcError, run
from assembler import assemble
from calculator import build, plot
from language import parse, Number, Binary, Call, Variable

class EmulatorTests(unittest.TestCase):
    def test_push(self):
        self.assertEqual(run([['PUSH', 3], ['HALT']]), 3)

    def test_variables(self):
        self.assertEqual(run([['LOAD', 'x'], ['LOAD', 'y'], ['ADD'], ['HALT']], x=2, y=3), 5)

    def test_binary_operations(self):
        for op, expected in [('ADD', 10), ('SUB', 6), ('MUL', 16), ('DIV', 4), ('POW', 64)]:
            with self.subTest(op=op):
                self.assertEqual(run([['PUSH', 8], ['PUSH', 2], [op], ['HALT']]), expected)

    def test_neg(self):
        self.assertEqual(run([['PUSH', 4], ['NEG'], ['HALT']]), -4)

    def test_functions(self):
        cases = [('sin', 0, 0), ('cos', 0, 1), ('tan', 0, 0), ('sqrt', 9, 3),
                 ('log', math.e, 1), ('log10', 100, 2), ('exp', 0, 1), ('abs', -3, 3)]
        for name, argument, expected in cases:
            with self.subTest(name=name):
                self.assertAlmostEqual(run([['PUSH', argument], ['CALL', name], ['HALT']]), expected)

    def test_bad_programs(self):
        cases = [[], [['HALT']], [['ADD'], ['HALT']], [['NEG'], ['HALT']],
                 [['CALL', 'sin'], ['HALT']], [['PUSH', 1]], [['BAD']],
                 [['PUSH', 1, 2], ['HALT']], [['PUSH', 1], ['PUSH', 2], ['HALT']],
                 [['PUSH', 1], ['HALT'], ['HALT']], [['LOAD', 'z'], ['HALT']],
                 [['LOAD', 'x'], ['HALT']], [['PUSH', float('inf')], ['HALT']],
                 [['PUSH', True], ['HALT']], [['PUSH', 1], ['CALL', 'bad'], ['HALT']],
                 ['PUSH'], [[[]]]]
        for program in cases:
            with self.subTest(program=program), self.assertRaises(CalcError):
                run(program)

    def test_math_errors(self):
        for expression in ('1/0', 'sqrt(-1)', 'log(0)', 'exp(1000)', '(-1)^0.5', '0^-1'):
            with self.subTest(expression=expression), self.assertRaises(CalcError):
                run(build(expression))

class LanguageTests(unittest.TestCase):
    def test_precedence(self):
        cases = {'2+3*4': 14, '(2+3)*4': 20, '2^3^2': 512,
                 '-2^2': -4, '(-2)^2': 4, '2^-2': .25, '8/2/2': 2,
                 '+2': 2, '1e-3 + .5': .501, '2**3': 8, 'sin(pi/2)': 1}
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertAlmostEqual(run(build(source)), expected)

    def test_two_variables(self):
        self.assertEqual(run(build('sin(x)+y^2'), x=0, y=3), 9)

    def test_tree(self):
        self.assertEqual(parse('sin(x)+2'), Binary('+', Call('sin', Variable('x')), Number(2)))

    def test_syntax_errors(self):
        for source in ('', '2+', '(2', '2)', 'z', '2x', 'sin()', 'sin(1,2)',
                       '__import__(1)', 'x.real', '1;2', '1e999', '2 3'):
            with self.subTest(source=source), self.assertRaises(CalcError):
                parse(source)

class AssemblerTests(unittest.TestCase):
    def test_comments_and_case(self):
        self.assertEqual(run(assemble('# начало\npush 2 # число\nPUSH 3\nADD\nHALT')), 5)

    def test_errors(self):
        for source in ('', 'PUSH 1', 'ADD\nHALT', 'PUSH nan\nHALT', 'LOAD z\nHALT',
                       'PUSH 1\nCALL abc\nHALT', 'PUSH 1\nHALT\nNEG', 'PUSH 1 2\nHALT',
                       'PUSH 1\nPUSH 2\nHALT', 'WRONG'):
            with self.subTest(source=source), self.assertRaises(CalcError):
                assemble(source)

class PlotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import matplotlib
        matplotlib.use('Agg')

    def test_graphs(self):
        with tempfile.TemporaryDirectory() as directory:
            for expression, dim in [('sin(x)', 1), ('x^2+y^2', 2), ('sqrt(x)', 1)]:
                with self.subTest(expression=expression):
                    path = Path(directory) / f'{dim}.png'
                    invalid = plot(build(expression), expression, dim, -2, 2, -2, 2, 11, path)
                    self.assertTrue(path.stat().st_size > 1000)
                    self.assertEqual(invalid, 5 if expression == 'sqrt(x)' else 0)

    def test_invalid_domain_and_options(self):
        with tempfile.TemporaryDirectory() as directory:
            for expr, dim, low, high, n in [('sqrt(-1)', 1, -2, 2, 11),
                                          ('y', 1, -2, 2, 11), ('x', 1, 2, -2, 11),
                                          ('x', 1, -2, 2, 1)]:
                with self.subTest(expr=expr, n=n), self.assertRaises(CalcError):
                    plot(build(expr), expr, dim, low, high, -2, 2, n, Path(directory)/'a.png')

if __name__ == '__main__':
    unittest.main(verbosity=2)
