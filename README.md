# Калькулятор с графиками

Язык Calc поддерживает переменные x и y, арифметические операции, степени и математические функции. Выражение разбирается в дерево, преобразуется в ассемблер и выполняется стековой машиной.

## Запуск

В терминале из корня проекта с Python 3.10+ выполните

    python3 -m pip install -r requirements.txt
    python3 calculator.py "sin(x)+y^2" --x 0 --y 3
    python3 calculator.py "sin(x)" --plot --output line.png
    python3 calculator.py "x^2+y^2" --plot --dim 2 --output surface.png
    python3 -m unittest discover -v

Первый пример даёт 9.0. Синтаксис приведён в [описании языка](LANGUAGE.md).
