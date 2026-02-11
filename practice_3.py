import random

def main():
    # Инициализируем пустой список
    array = []

    # Длина массива
    n = 15
    minimal_positive = 50     # минимальное положительное (стартовое значение)
    maximum_negative = -50    # максимальное отрицательное (стартовое значение)
    indx_min_pos = 0
    indx_max_neg = 0

    # Заполняем массив случайными числами из [-50; 50]
    for _ in range(n):
        array.append(random.randint(-50, 50))

    print("Исходный массив:", array)

    # Находим минимальное положительное и максимальное отрицательное
    for i in range(n):
        if array[i] >= 0 and array[i] < minimal_positive:
            minimal_positive = array[i]
            indx_min_pos = i

        if array[i] < 0 and array[i] > maximum_negative:
            maximum_negative = array[i]
            indx_max_neg = i

    print("Индекс минимального положительного:", indx_min_pos)
    print("Индекс максимального отрицательного:", indx_max_neg)

    # Расстояние
    distance = indx_min_pos - indx_max_neg

    # Функция смещения элементов
    def offset(beginning):
        for i in range(beginning, n):
            array[i - abs(distance) + 1] = array[i]

    # В зависимости от того, кто ближе к концу массива — смещаем
    if distance < 0:
        offset(indx_max_neg)
    else:
        offset(indx_min_pos)

    # Уменьшаем размер массива
    array = array[: n - abs(distance) + 1]

    print("Результат:", array)


if __name__ == "__main__":
    main()
