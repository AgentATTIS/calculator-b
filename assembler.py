"""Ассемблер: текстовый файл инструкций -> JSON байткод."""
import argparse
import json
from pathlib import Path
from emulator import CalcError, FUNCTIONS, BINARY, finite

def assemble(source):
    code, depth = [], 0
    halted = False
    for line_no, line in enumerate(source.splitlines(), 1):
        parts = line.split('#', 1)[0].split()
        if not parts:
            continue
        try:
            if halted:
                raise CalcError('Код после HALT')
            op, *args = parts
            op = op.upper()
            expected = 1 if op in ('PUSH', 'LOAD', 'CALL') else 0
            if len(args) != expected:
                raise CalcError('Неверное число операндов')
            if op == 'PUSH':
                args = [finite(float(args[0]))]
                depth += 1
            elif op == 'LOAD':
                if args[0] not in ('x', 'y'):
                    raise CalcError('Разрешены только x и y')
                depth += 1
            elif op in BINARY:
                if depth < 2:
                    raise CalcError('Недостаточно значений в стеке')
                depth -= 1
            elif op in ('NEG', 'CALL'):
                if depth < 1:
                    raise CalcError('Стек пуст')
                if op == 'CALL' and args[0] not in FUNCTIONS:
                    raise CalcError('Неизвестная функция')
            elif op == 'HALT':
                if depth != 1:
                    raise CalcError('В стеке должен остаться один результат')
                halted = True
            else:
                raise CalcError('Неизвестная операция')
            code.append([op, *args])
        except ValueError as exc:
            raise CalcError(f'Строка {line_no}: {exc}') from exc
    if not halted:
        raise CalcError('Нет HALT')
    return code

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', help='Текстовый файл .asm или .txt')
    p.add_argument('output', help='Выходной файл .json')
    a = p.parse_args()
    try:
        result = assemble(Path(a.input).read_text(encoding='utf-8-sig'))
        Path(a.output).write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(f'Сохранено инструкций: {len(result)}')
    except (OSError, ValueError) as exc:
        p.exit(1, f'Ошибка: {exc}\n')
