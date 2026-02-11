import math

def solve_quadratic(a, b, c):
    if a == 0:
        raise ValueError("Это не квадратное уравнение (a = 0).")

    D = b**2 - 4*a*c

    if D > 0:
        x1 = (-b + math.sqrt(D)) / (2*a)
        x2 = (-b - math.sqrt(D)) / (2*a)
        return ("Два корня", x1, x2)

    elif D == 0:
        x = -b / (2*a)
        return ("Один корень", x)

    else:
        real = -b / (2*a)
        imag = math.sqrt(-D) / (2*a)
        x1 = complex(real,  imag)
        x2 = complex(real, -imag)
        return ("Комплексные корни", x1, x2)

# Передаем коэффициенты
result = solve_quadratic(1, -3, 2)
print(result)
