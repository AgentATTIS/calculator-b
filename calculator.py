"""Вычисления и графики функций одной и двух переменных."""
import argparse
import math
from emulator import CalcError, finite, run
from assembler import assemble
from language import parse, compile_tree

def build(expression):
    return assemble(compile_tree(parse(expression)))

def sample(program, x, y=None):
    try:
        return run(program, **({'x': x} if y is None else {'x': x, 'y': y}))
    except CalcError:
        return float('nan')

def plot(program, expression, dimension, xmin, xmax, ymin, ymax, n, output=None):
    if dimension not in (1, 2):
        raise CalcError('Размерность должна быть 1 или 2')
    for value in (xmin, xmax, ymin, ymax):
        finite(value)
    if not xmin < xmax or not ymin < ymax:
        raise CalcError('Минимум диапазона должен быть меньше максимума')
    if not 10 <= n <= 300:
        raise CalcError('Число точек должно быть от 10 до 300')
    if dimension == 1 and ['LOAD', 'y'] in program:
        raise CalcError('Для выражения с y выберите --dim 2')
    import numpy as np
    import matplotlib.pyplot as plt
    xs = np.linspace(xmin, xmax, n)
    fig = plt.figure()
    if dimension == 1:
        values = np.array([sample(program, float(x)) for x in xs])
        ax = fig.add_subplot(111)
        ax.plot(xs, values)
        ax.set_ylabel('f(x)')
        ax.grid(True)
    else:
        ys = np.linspace(ymin, ymax, n)
        xx, yy = np.meshgrid(xs, ys)
        values = np.array([[sample(program, float(x), float(y)) for x in xs] for y in ys])
        ax = fig.add_subplot(111, projection='3d')
        ax.plot_surface(xx, yy, np.ma.masked_invalid(values), cmap='viridis')
        ax.set_ylabel('y')
        ax.set_zlabel('f(x, y)')
    invalid = int(np.count_nonzero(~np.isfinite(values)))
    if invalid == values.size:
        plt.close(fig)
        raise CalcError('На выбранной сетке нет допустимых точек')
    ax.set_xlabel('x')
    ax.set_title(expression)
    fig.tight_layout()
    if output:
        fig.savefig(output, dpi=150)
    else:
        plt.show()
    plt.close(fig)
    return invalid

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('expression', nargs='?', help='Например: sin(x) + y^2')
    p.add_argument('--x', type=float, default=0)
    p.add_argument('--y', type=float, default=0)
    p.add_argument('--plot', action='store_true')
    p.add_argument('--dim', type=int, choices=(1, 2), default=1)
    p.add_argument('--xmin', type=float, default=-5)
    p.add_argument('--xmax', type=float, default=5)
    p.add_argument('--ymin', type=float, default=-5)
    p.add_argument('--ymax', type=float, default=5)
    p.add_argument('--n', type=int, default=101)
    p.add_argument('--output', help='Сохранить график в PNG')
    a = p.parse_args()
    try:
        expression = a.expression if a.expression is not None else input('Введите выражение: ')
        program = build(expression)
        if a.plot:
            skipped = plot(program, expression, a.dim, a.xmin, a.xmax,
                           a.ymin, a.ymax, a.n, a.output)
            print(f'График построен. Недопустимых точек: {skipped}')
        else:
            print(run(program, x=a.x, y=a.y))
    except EOFError:
        p.exit(1, "Ошибка: Выражение не введено\n")
    except (ValueError, OSError, ImportError) as exc:
        p.exit(1, f'Ошибка: {exc}\n')
