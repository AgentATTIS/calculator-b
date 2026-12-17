"""Язык Calc: собственный лексер, Pratt-парсер, AST и компилятор."""
import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path
from emulator import CalcError, FUNCTIONS

@dataclass(frozen=True)
class Number:
    value: float

@dataclass(frozen=True)
class Variable:
    name: str

@dataclass(frozen=True)
class Unary:
    op: str
    operand: object

@dataclass(frozen=True)
class Binary:
    op: str
    left: object
    right: object

@dataclass(frozen=True)
class Call:
    name: str
    argument: object

TOKEN = re.compile(r'\s*(?:(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([A-Za-z_]\w*)|(\*\*|[+*/^(),-]))')

def tokenize(source):
    tokens, pos = [], 0
    while pos < len(source):
        if not source[pos:].strip():
            break
        match = TOKEN.match(source, pos)
        if not match:
            raise CalcError(f'Недопустимый символ в позиции {pos+1}')
        tokens.append(next(g for g in match.groups() if g is not None))
        pos = match.end()
    return tokens + ['<EOF>']

class Parser:
    def __init__(self, source):
        self.tokens = tokenize(source)
        self.i = 0

    def peek(self):
        return self.tokens[self.i]

    def take(self):
        t = self.peek()
        if t != '<EOF>':
            self.i += 1
        return t

    def expect(self, token):
        if self.take() != token:
            raise CalcError(f'Ожидалось {token}')

    def expression(self, minimum=0):
        token = self.take()
        if token in ('+', '-'):
            left = Unary(token, self.expression(30))
        elif token == '(':
            left = self.expression()
            self.expect(')')
        elif token[0].isdigit() or token.startswith('.'):
            value = float(token)
            if not math.isfinite(value):
                raise CalcError('Слишком большая константа')
            left = Number(value)
        elif token in ('x', 'y'):
            left = Variable(token)
        elif token in ('pi', 'e'):
            left = Number(getattr(math, token))
        elif token in FUNCTIONS:
            self.expect('(')
            left = Call(token, self.expression())
            self.expect(')')
        else:
            raise CalcError(f'Неизвестное имя или ожидалось выражение: {token}')
        powers = {'+': (10, 11), '-': (10, 11), '*': (20, 21),
                  '/': (20, 21), '^': (40, 40), '**': (40, 40)}
        while self.peek() in powers:
            op = self.peek()
            lb, rb = powers[op]
            if lb < minimum:
                break
            self.take()
            left = Binary(op, left, self.expression(rb))
        return left

def parse(source):
    if len(source) > 4000:
        raise CalcError('Выражение длиннее 4000 символов')
    try:
        parser = Parser(source)
        tree = parser.expression()
        if parser.peek() != '<EOF>':
            raise CalcError(f'Лишний токен: {parser.peek()}')
        return tree
    except RecursionError as exc:
        raise CalcError('Слишком глубокое выражение') from exc

def compile_tree(tree):
    lines = []
    def visit(node):
        if isinstance(node, Number):
            lines.append(f'PUSH {node.value!r}')
        elif isinstance(node, Variable):
            lines.append(f'LOAD {node.name}')
        elif isinstance(node, Unary):
            visit(node.operand)
            if node.op == '-':
                lines.append('NEG')
        elif isinstance(node, Binary):
            visit(node.left)
            visit(node.right)
            lines.append({'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV',
                          '^': 'POW', '**': 'POW'}[node.op])
        elif isinstance(node, Call):
            visit(node.argument)
            lines.append(f'CALL {node.name}')
        else:
            raise CalcError('Неизвестный узел AST')
    try:
        visit(tree)
    except RecursionError as exc:
        raise CalcError('Слишком глубокое дерево') from exc
    return '\n'.join(lines + ['HALT']) + '\n'

def save_tree(tree, path):
    # repr датаклассов является корректным Python-кодом конструктора дерева.
    Path(path).write_text('from language import Number, Variable, Unary, Binary, Call\n\n'
                          + 'tree = ' + repr(tree) + '\n', encoding='utf-8')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', help='Файл с выражением Calc')
    p.add_argument('--asm', default='program.asm')
    p.add_argument('--ast', default='syntax_tree.py')
    a = p.parse_args()
    try:
        tree = parse(Path(a.input).read_text(encoding='utf-8-sig'))
        Path(a.asm).write_text(compile_tree(tree), encoding='utf-8')
        save_tree(tree, a.ast)
        print(f'Созданы {a.asm} и {a.ast}')
    except (OSError, ValueError) as exc:
        p.exit(1, f'Ошибка: {exc}\n')
