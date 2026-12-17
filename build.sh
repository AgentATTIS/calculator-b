#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m compileall -q ./*.py
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
printf '%s\n' 'sin(x)+y^2' > "$out/expression.txt"
python3 language.py "$out/expression.txt" --asm "$out/program.asm" --ast "$out/tree.py"
python3 assembler.py "$out/program.asm" "$out/program.json"
result=$(python3 emulator.py "$out/program.json" --x 0 --y 3)
echo "sin(0)+3^2 = $result"
test "$result" = 9.0
