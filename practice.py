import math
import numpy as np
import sympy as sp

# def f(x):
#     return -np.cbrt((2 * ((x - 2) ** 2) * (5 - x)))

# Метод золотого сечения
# k = 0
# a0, b0, epsilon, = 2, 5, 0.001
# l = b0 - a0
# l0 = l
# tau = (np.sqrt(5) - 1) / 2
# n = np.log(epsilon / l) / np.log(tau)
# alpha = b0 - tau * (b0 - a0) 
# beta = a0 + tau * (b0 - a0)
# while (abs(l) > epsilon):
#     if (f(alpha) < f(beta)):
#         b0 = beta
#         beta = alpha
#         alpha = a0 + b0 - alpha
#     else:
#         a0 = alpha
#         alpha = beta
#         beta = a0 + b0 - beta
#     l = b0 - a0
#     k += 1
# x = (a0 + b0)/2
# print('Глобальный минимум в точке', x, 'равен', f(x))
# print('Количество итераций + 1:', k + 1)
# print('Теоретический результат:', np.ceil(n) + 1)
# print('Фактическое уменьшение', l / l0)
# print('Теоретическая оценка уменьшения', tau ** k)
# Коэффициент сокращения одного шага 
# (отношение длины нового интервала к предыдущему)
# равна tau = (np.sqrt(5) - 1) / 2 = 0.618 (на 61.8%),
# т.е. через k итераций интервал отрезок сократится до l0 * tau^k,
# Требуемое число итераций для точности ε = 0.001
# равно np.log(epsilon / l) / np.log(tau) = 16.6379,
# Следовательно длина отрезка после всех итераций будет равна 0.00084

#  Метод поразрядного поиска
# a0, b0, epsilon = 2, 5, 0.0001
# h = (b0 - a0) / 4
# x0 = a0
# fx0 = f(x0)
# while (True):
#     x1 = x0 + h
#     fx1 = f(x1)
#     if (fx0 > fx1):
#         x0 = x1
#         fx0 = fx1
#         if (a0 < x0 + h < b0):
#             continue
#         else:
#             if (np.abs(h) <= epsilon):
#                 break
#             else:
#                 h = -h / 4
#                 continue
#     else:
#         if (np.abs(h) <= epsilon):
#             break
#         else:
#             x0 = x1
#             fx0 = fx1
#             h = -h / 4
#             continue
# print('Глобальный минимум в точке', x0, 'равен', f(x0))
# -------------------------------------------------------
# def f(x): 
#     return x**2 + math.exp(-x)
# def f(x):
#     return -math.cbrt((2 * ((x - 2) ** 2) * (5 - x)))

# x_symb = sp.Symbol('x')
# func = x_symb**2 + sp.exp(-x_symb)
# func = sp.cbrt((2 * ((x_symb - 2) ** 2) * (5 - x_symb)))
# df = sp.diff(func, x_symb)
# df2 = sp.diff(df, x_symb)
# df_num = sp.lambdify(x_symb, df, 'numpy')
# df2_num = sp.lambdify(x_symb, df2, 'numpy')
# a, b, epsilon, k = -0.5, 1.5, 0.001, 0
# dfa, dfb = df_num(a), df_num(b)

# # Методы первого порядка: метод хорд

# if dfa * dfb >= 0:
#     print("На отрезке нет корня производной (минимум на границе)")
#     if f(a) < f(b): x_min = a 
#     else: x_min = b
# else :
#     while True:
#         # Точка пересечения хорды с осью x считается следующим приближением корня
#         x = a - (b - a) * dfa / (dfb - dfa)
#         dfx = df_num(x)
#         if (abs(dfx) <= epsilon) :
#             break
#         else:
#             # переход к новому отрезку
#             if (dfx > 0):
#                 # корень лежит между a и x
#                 b = x
#                 dfb = dfx
#             else:
#                 # корень лежит между x и b
#                 a = x
#                 dfa = dfx
#         k += 1
#         x_min = x
# print('Глобальный минимум в точке', x_min, 'равен', f(x_min))

# Методы второго порядка: метод Ньютона-Рафсона
# обеспечивает убывание целевой функции на каждой итерации
# def tau(x):
#     difx = df_num(x)
#     xt = x_tilde(x)
#     tilde = df_num(xt)
#     return (difx ** 2) / (difx ** 2 + tilde ** 2)

# def x_tilde(x):
#     return x - df_num(x) / df2_num(x)

# if dfa * dfb > 0:
#     print("На отрезке нет корня производной")
# else:
#     x = -100.0
#     while True:
#         d1 = df_num(x)
#         d2 = df2_num(x)
#         t = tau(x)
#         # очередное приближение корня рассчитывается по формуле
#         x = x - t * (d1 / d2)
#         if (abs(df_num(x)) < epsilon):
#             break
#         k += 1
#     print('Глобальный минимум в точке', x, 'равен', f(x), k)

# def f(x):
#     return (x - 0.9) ** 2 + (x - 1.1) ** 4

# def df(x):
#     return 2 * x - 1.8 + 4 * (x - 1.1) ** 3

# a, b, epsilon = 0.8, 1.2, 0.015

# # Находим константу Липшица
# values = np.linspace(a, b, 100)
# diff_values = np.abs(df(values))
# l = np.max(diff_values)


# # # Метод равномерного перебора
# h = 2 * epsilon / l
# # Выражаю n, которая должна удовлетворять условию xn-1 < b - h / 2 <= x1 + (n - 1) * h
# # где x1 = a + h / 2, xn-1 = x1 + (n - 2) * h
# n = int(np.ceil((b - a) / h))

# # print(n)
# # print((b - a + h /2)/ (h + 1/2))
# # print((b - a + (3 * h) / 2) / (h + 1/2))

# min_point = a
# min_value = 10 ** 9

# for i in range(1, n + 1):
#     if (i == 1):
#         x = a + h / 2
#     elif (i == n):
#         x = min(x + h, b)
#     else:
#         x = x + h

#     value = f(x)

#     if (value < min_value):
#         min_point = x
#         min_value = value

# print('Глобальный минимум в точке', min_point, 'равен', min_value)

# # Метод ломанных
# # Вычисляем x0 и y0
# x0 = (f(a) - f(b) + l * (a + b)) / (2 * l)  
# y0 = (f(a) + f(b) + l * (a - b)) / 2 

# p0 = y0

# # 1
# increment = (f(x0) - p0) / (2 * l)
# x1 = x0 - increment
# x11 = x0 + increment
# p1 = (f(x0) + p0) / 2

# # Добавляем в массив пару (без пары с наименьшим p)
# array = [[x11, p1]]
# # Добавляем пару, которую исключили, в массив удаленных
# deleted = [[x1, p1]]

# # 2
# # Находим следующие пары на основе исключенной пары
# increment = (f(x1) - p1) / (2 * l)
# x2 = x1 - increment
# x22 = x1 + increment
# p2 = (f(x1) + p1) / 2

# # Итога получаем три пары
# array.extend([[x2, p2], [x22, p2]])
# k = 0

# # Далее продолжаем по аналогии эти действия пока не выполнится условие выхода
# while (2 * l * increment > epsilon):
#     k += 1
#     # Ищем пару, у которой второй компонент наименьший
#     min_index, min_pair = min(enumerate(array), key=lambda x: x[1][1])
#     # Исключаем из рассматриваемого множества. Добавляем в список удаленных 
#     deleted.append(array.pop(min_index))
#     # На основе исключенной пары сосздаем новые пары
#     increment = (f(min_pair[0]) - min_pair[1]) / (2 * l)
#     xn1 = min_pair[0] - increment
#     xn11 = min_pair[0] + increment
#     pn1 = (f(min_pair[0]) + min_pair[1]) / 2
#     # Добавляем в массив две новые пары
#     array.extend([[xn1, pn1], [xn11, pn1]])

# x = deleted[len(deleted) - 1][0]
# # Ответом является последняя добавленная пара в массив удаленных
# print('Глобальный минимум в точке', x, 'равен', f(x),  sep=' ')
# print(array)
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------------------------


# 10 лаба
x, y = sp.symbols('x y')
# определяем функцию
f = sp.sqrt(1 + 2*x**2 + y**2) + sp.exp(x**2 + 2*y**2) - x - y
# градиент (частные производные)
dx = sp.diff(f, x)
dy = sp.diff(f, y)

def golden_method(phi, a = -20, b = 20, epsilon=0.001):
    tau = (math.sqrt(5) - 1) / 2
    c = b - tau * (b - a)
    d = a + tau * (b - a)
    
    while abs(b - a) > epsilon:
        if phi(c) < phi(d):
            b = d
            d = c
            c = b - tau * (b - a)
        else:
            a = c
            c = d
            d = a + tau * (b - a)

    return (a + b) / 2

def gradient(x_value, y_value):
    return (float(dx.subs({x: x_value, y: y_value})), float(dy.subs({x: x_value, y: y_value})))

def phi(alpha):
    return f(xy[0] + alpha * p[0], xy[1] + alpha * p[1])

def B(xy, xy_prev):
    grad_xy = gradient(xy[0], xy[1])
    grad_xy_prev = gradient(xy_prev[0], xy_prev[1])
    return (grad_xy[0] ** 2 + grad_xy[1] ** 2) / (grad_xy_prev[0]** 2 + grad_xy_prev[1]**2)

def check(x, y):
    return math.sqrt(x ** 2 + y ** 2)

def f(x, y): 
    return math.sqrt(1 + 2*x**2 + y**2) + x / 2 - y / 2
# Выбираем произвольное начальное приближение
xy = [30, 9]
k = 0 
n = 2
epsilon = 0.0001
p = None
# Вычисляем градиент (частные производные в точках x и y)
grad = gradient(xy[0], xy[1])

for i in range(0, 1000):
    xy_prev = xy.copy()
    if k == 0:
        # меняем направление
        p = (-grad[0], -grad[1])

    # решаем задачу одномерной минимизации
    alpha = golden_method(phi)
    # Находим следующее приближение
    xy = [xy[0] + alpha * p[0], xy[1] + alpha * p[1]]
    # обновляем градиент
    grad = gradient(xy[0], xy[1])
    if check(grad[0], grad[1]) <= epsilon: break
    else:
        if k == n:
            # делаем рестарт
            k = 0
        else:
            # Вычисляем коэффициент beta и находим новое направление поиска
            beta = B(xy, xy_prev)
            p = (-grad[0] + beta * p[0] , -grad[1] + beta * p[1])
            k += 1

print('Глобальный минимум в точке', xy, 'равен', f(xy[0], xy[1]))
print(k)

# def check_hessian_definiteness(hessian):
#     # Вычисляем собственные значения
#     eigenvalues = np.linalg.eigvals(hessian)
    
#     if all(eig > 0 for eig in eigenvalues):
#         return 'Положительная'
#     elif all(eig < 0 for eig in eigenvalues):
#         return 'Отрицательная'
#     elif any(eig == 0 for eig in eigenvalues):
#         return 'Вырожденная матрица'
#     else: 
#         return 'Знакопеременная'

# # # Метод Ньютона
# x_sym, y_sym = sp.symbols('x y')
# # определяем функцию
# f_sym = (x_sym + 9*y_sym)**4 + (y_sym - 15)**2
# # градиент (частные производные)
# grad_f_sym = sp.Matrix([sp.diff(f_sym, x_sym), sp.diff(f_sym, y_sym)])
# hessian_sym = sp.hessian(f_sym, [x_sym, y_sym])
# # Преобразуем в численные функции
# grad_f_numeric = sp.lambdify([x_sym, y_sym], grad_f_sym, 'numpy')
# hessian_numeric = sp.lambdify([x_sym, y_sym], hessian_sym, 'numpy')

# def f(x, y): return (x + 9 * y) ** 4 + (y - 15) ** 2

# # начальное приближение
# x = np.array([-6.0, 5.0])
# epsilon = 0.25
# k = 0
# g = None

# while True:
#     # вычисляем градиент и матрицу Гессе
#     g = grad_f_numeric(x[0], x[1])
#     h = hessian_numeric(x[0], x[1])

#     # преобразуем матрицу в вектор
#     g = np.array(g).flatten()

#     # решаем систему линейных уравнений
#     p = np.linalg.solve(h, -g)
#     # проверка условия выхода
#     if np.linalg.norm(p) <= epsilon : break

#     # вычисляем очередное прибличжение
#     x = x + p
#     k += 1

# if (check_hessian_definiteness(h) == 'Положительная'):
#     print('Нашли точку минимума')
# elif (check_hessian_definiteness(h) == 'Отрицательная'):
#     print('Нашли точку максимума')
# elif (check_hessian_definiteness(h) == 'Знакопеременная'):
#     print('Нашли седловую точку. Не является точкой экстремума. Нужна дополнительная проверка')
# else:
#     print('Неопределенная точка')
# print(f"x = ({x[0]:.15f}, {x[1]:.15f})", '\n', 'Количество итераций: ', k, sep='')
# print(f(x[0], x[1]))
