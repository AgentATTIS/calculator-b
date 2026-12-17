"""Операторное покрытие и исходы if в четырёх модулях. Python 3.14."""
import ast
from pathlib import Path
import subprocess
import sys
import tempfile

modules = ('emulator', 'assembler', 'language', 'calculator')
targets = set()


class Probe(ast.NodeTransformer):
    def visit(self, node):
        key = f'{module}:{getattr(node, "lineno", 0)}:{getattr(node, "col_offset", 0)}'
        super().visit(node)
        if isinstance(node, ast.If):
            targets.update({key+'T', key+'F'})
            node.test = ast.Call(ast.Name('_decision', ast.Load()),
                                 [ast.Constant(key), node.test], [])
        if isinstance(node, ast.stmt):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                return node
            targets.add(key+'S')
            return [ast.parse(f'_mark({key+"S"!r})').body[0], node]
        return node


root = Path(__file__).parent
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for module in modules:
        tree = ast.parse((root / (module+'.py')).read_text(encoding='utf-8'))
        instrumented = ast.unparse(ast.fix_missing_locations(Probe().visit(tree)))
        (folder / (module+'.py')).write_text('''def _mark(key):
    with open("hits.txt", "a") as log:
        print(key, file=log)

def _decision(key, value):
    flag = bool(value)
    _mark(key + ("T" if flag else "F"))
    return flag

''' + instrumented, encoding='utf-8')
    for test in root.glob('test_*.py'):
        (folder/test.name).write_bytes(test.read_bytes())
    subprocess.run([sys.executable, '-m', 'unittest', 'discover'], cwd=tmp, check=True)
    hits = set((folder/'hits.txt').read_text().splitlines())
    for suffix in [('S',), ('T', 'F')]:
        group = {key for key in targets if key.endswith(suffix)}
        print(suffix, len(hits & group), len(group), round(100*len(hits & group)/len(group), 2))
