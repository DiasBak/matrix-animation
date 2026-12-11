# Лабораторная работа № 4. Управление версиями проекта
# Проект (вариант 2): анимация алгебраических операций над матрицами.
# Программа наглядно показывает сложение, вычитание и умножение двух матриц,
# транспонирование и построение обратной матрицы: на экран выводятся
# исходные матрицы, а результирующая заполняется по одному элементу с задержкой.
#
# Запуск: python laba_4.py

import os
import time


# ===== Часть 1. Вывод матриц на экран и анимация =====

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def fmt(value):
    if value is None:
        return '?'
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


def render(title, matrices, current=None):
    """matrices — список пар (имя, матрица); current — (i, j) ячейка результата."""
    width = max(len(fmt(v)) for _, m in matrices for row in m for v in row) + 2
    height = max(len(m) for _, m in matrices)
    lines = [title, '']
    header = ''
    for name, m in matrices:
        header += name.center(width * len(m[0]) + 4)
    lines.append(header)
    for r in range(height):
        line = ''
        for k, (name, m) in enumerate(matrices):
            block = ''
            if r < len(m):
                for c, v in enumerate(m[r]):
                    cell = fmt(v).rjust(width)
                    if k == len(matrices) - 1 and current == (r, c):
                        cell = ('[' + fmt(v) + ']').rjust(width)
                    block += cell
                block = '|' + block + ' |'
            else:
                block = ' ' * (width * len(m[0]) + 3)
            line += block + ' '
        lines.append(line)
    return '\n'.join(lines)


def animate(title, sources, steps, rows, cols, delay=0.8):
    """Показывает исходные матрицы и по шагам заполняет результирующую."""
    result = [[None] * cols for _ in range(rows)]
    for i, j, value, note in steps:
        result[i][j] = value
        clear()
        print(render(title, sources + [('Результат', result)], (i, j)))
        print('\n' + note)
        time.sleep(delay)
    clear()
    print(render(title, sources + [('Результат', result)]))
    print('\nГотово.')
    return result


# ===== Часть 2. Сложение, вычитание и умножение матриц =====
# Функции-генераторы: по одному шагу возвращают (строка, столбец, значение, пояснение).

def check_same_size(a, b):
    if len(a) != len(b) or len(a[0]) != len(b[0]):
        raise ValueError('Матрицы должны быть одного размера')


def add_steps(a, b):
    check_same_size(a, b)
    for i in range(len(a)):
        for j in range(len(a[0])):
            value = a[i][j] + b[i][j]
            yield i, j, value, f'C[{i+1}][{j+1}] = {a[i][j]} + {b[i][j]} = {value}'


def sub_steps(a, b):
    check_same_size(a, b)
    for i in range(len(a)):
        for j in range(len(a[0])):
            value = a[i][j] - b[i][j]
            yield i, j, value, f'C[{i+1}][{j+1}] = {a[i][j]} - {b[i][j]} = {value}'


def mul_steps(a, b):
    if len(a[0]) != len(b):
        raise ValueError('Число столбцов A должно равняться числу строк B')
    for i in range(len(a)):
        for j in range(len(b[0])):
            parts = [f'{a[i][k]}*{b[k][j]}' for k in range(len(b))]
            value = sum(a[i][k] * b[k][j] for k in range(len(b)))
            yield i, j, value, f'C[{i+1}][{j+1}] = ' + ' + '.join(parts) + f' = {value}'
