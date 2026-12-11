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


# ===== Часть 3. Транспонированная и обратная матрицы =====
# Обратная матрица строится через алгебраические дополнения: A^-1[i][j] = A_ji / det(A).

def minor(m, row, col):
    return [r[:col] + r[col + 1:] for k, r in enumerate(m) if k != row]


def determinant(m):
    if len(m) == 1:
        return m[0][0]
    if len(m) == 2:
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]
    return sum((-1) ** j * m[0][j] * determinant(minor(m, 0, j)) for j in range(len(m)))


def transpose_steps(a):
    for i in range(len(a[0])):
        for j in range(len(a)):
            yield i, j, a[j][i], f'T[{i+1}][{j+1}] = A[{j+1}][{i+1}] = {a[j][i]}'


def inverse_steps(a):
    n = len(a)
    if any(len(row) != n for row in a):
        raise ValueError('Обратная матрица есть только у квадратной матрицы')
    det = determinant(a)
    if det == 0:
        raise ValueError('Определитель равен 0 — обратной матрицы нет')
    for i in range(n):
        for j in range(n):
            cof = (-1) ** (i + j) * determinant(minor(a, j, i)) if n > 1 else 1
            value = round(cof / det, 3)
            yield i, j, value, f'A^-1[{i+1}][{j+1}] = A{j+1}{i+1} / det = {cof} / {det} = {value}'


# ===== Часть 4. Меню и запуск =====

DEMO_A = [[2, 1, 3], [0, 4, 1], [5, 2, 0]]
DEMO_B = [[1, 0, 2], [3, 1, 4], [2, 5, 1]]


def read_matrix(name):
    rows = int(input(f'Число строк матрицы {name}: '))
    print(f'Введите строки матрицы {name} через пробел:')
    return [[float(x) if '.' in x else int(x) for x in input(f'  строка {i+1}: ').split()]
            for i in range(rows)]


def main():
    print('Анимация операций над матрицами')
    use_demo = input('Взять готовые матрицы 3x3? (д/н): ').strip().lower() != 'н'
    a = DEMO_A if use_demo else read_matrix('A')
    b = DEMO_B if use_demo else read_matrix('B')
    delay = float(input('Задержка между шагами, сек (например 0.8): ') or 0.8)

    menu = {
        '1': ('Сложение A + B', lambda: (add_steps(a, b), len(a), len(a[0]), [('A', a), ('B', b)])),
        '2': ('Вычитание A - B', lambda: (sub_steps(a, b), len(a), len(a[0]), [('A', a), ('B', b)])),
        '3': ('Умножение A * B', lambda: (mul_steps(a, b), len(a), len(b[0]), [('A', a), ('B', b)])),
        '4': ('Транспонирование A', lambda: (transpose_steps(a), len(a[0]), len(a), [('A', a)])),
        '5': ('Обратная матрица A', lambda: (inverse_steps(a), len(a), len(a), [('A', a)])),
    }
    while True:
        print()
        for key, (title, _) in menu.items():
            print(f'{key}. {title}')
        print('0. Выход')
        choice = input('Выберите операцию: ').strip()
        if choice == '0':
            break
        if choice not in menu:
            print('Нет такого пункта')
            continue
        title, make = menu[choice]
        try:
            steps, rows, cols, sources = make()
            animate(title, sources, steps, rows, cols, delay)
        except ValueError as err:
            print('Ошибка:', err)
        input('\nEnter — вернуться в меню')


if __name__ == '__main__':
    main()
