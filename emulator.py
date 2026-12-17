"""Стековая виртуальная машина калькулятора. Python 3.10+."""
import argparse
import json
import math
from pathlib import Path

FUNCTIONS = {n: getattr(math, n) for n in
             ('sin', 'cos', 'tan', 'sqrt', 'log', 'log10', 'exp')}
FUNCTIONS['abs'] = abs
BINARY = {'ADD': lambda a, b: a+b, 'SUB': lambda a, b: a-b,
          'MUL': lambda a, b: a*b, 'DIV': lambda a, b: a/b,
          'POW': lambda a, b: a**b}

class CalcError(ValueError):
    """Ошибка программы или вычисления в вещественных числах."""

def finite(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalcError('Ожидалось вещественное число')
    try:
        value = float(value)
    except OverflowError as exc:
        raise CalcError('Переполнение') from exc
    if not math.isfinite(value):
        raise CalcError('Переполнение или нечисловое значение')
    return value

def run(program, **variables):
    if not isinstance(program, list) or not program:
        raise CalcError('Пустая или неверная программа')
    stack = []
    for pc, instruction in enumerate(program):
        try:
            if not isinstance(instruction, list) or not instruction:
                raise CalcError('Неверная инструкция')
            op, *args = instruction
            if not isinstance(op, str):
                raise CalcError('Неверный код операции')
            arity = 1 if op in ('PUSH', 'LOAD', 'CALL') else 0
            if len(args) != arity:
                raise CalcError('Неверное число операндов')
            if op == 'PUSH':
                stack.append(finite(args[0]))
            elif op == 'LOAD':
                name = args[0]
                if name not in ('x', 'y') or name not in variables:
                    raise CalcError('Переменная не задана или не разрешена')
                stack.append(finite(variables[name]))
            elif op in BINARY:
                if len(stack) < 2:
                    raise CalcError('Недостаточно значений в стеке')
                b, a = stack.pop(), stack.pop()
                stack.append(finite(BINARY[op](a, b)))
            elif op == 'NEG':
                if not stack:
                    raise CalcError('Стек пуст')
                stack[-1] = -stack[-1]
            elif op == 'CALL':
                if not isinstance(args[0], str) or args[0] not in FUNCTIONS:
                    raise CalcError('Неизвестная функция')
                if not stack:
                    raise CalcError('Стек пуст')
                stack[-1] = finite(FUNCTIONS[args[0]](stack[-1]))
            elif op == 'HALT':
                if pc != len(program)-1 or len(stack) != 1:
                    raise CalcError('HALT должен завершать программу с одним результатом')
                return stack[0]
            else:
                raise CalcError('Неизвестная операция')
        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:
            raise CalcError(f'Инструкция {pc+1}: {exc}') from exc
    raise CalcError('Нет HALT')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file', help='JSON программа')
    p.add_argument('--x', type=float)
    p.add_argument('--y', type=float)
    a = p.parse_args()
    try:
        values = {k: v for k, v in vars(a).items() if k in ('x', 'y') and v is not None}
        print(run(json.loads(Path(a.file).read_text(encoding='utf-8-sig')), **values))
    except (OSError, ValueError) as exc:
        p.exit(1, f'Ошибка: {exc}\n')
