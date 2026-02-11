import time
import sys
try:
    A = list(map(int, input("Введите элементы массива через пробел: ").split()))
except ValueError:
    print("Ошибка: Введите только целые числа.")
    sys.exit()
min_pos = None
max_neg = None
idx_min_pos = -1
idx_max_neg = -1
for i, x in enumerate(A):
    if x > 0:
        if min_pos is None or x < min_pos:
            min_pos = x
            idx_min_pos = i
    elif x < 0:
        if max_neg is None or x > max_neg:
            max_neg = x
            idx_max_neg = i
if idx_min_pos == -1 or idx_max_neg == -1:
    print("В массиве отсутствует либо положительный, либо отрицательный элемент.")
    print("Удаление невозможно. Машина Тьюринга не будет запущена.")
    sys.exit()
print(f"Минимальный положительный элемент: {min_pos} (индекс {idx_min_pos})")
print(f"Максимальный отрицательный элемент: {max_neg} (индекс {idx_max_neg})")
start_idx = min(idx_min_pos, idx_max_neg)
end_idx = max(idx_min_pos, idx_max_neg)
print(f"Элементы для удаления находятся между индексами {start_idx} и {end_idx} (не включая границы).")
tape = [str(x) for x in A]
tape.extend(['_'] * 20)
print(f"Начальная лента: {' '.join(tape[:len(A)])}")
head = 0
state = 'q0'
step = 0
delete_mode = False
print("\n=== Запуск машины Поста ===")
print("Состояния машины:")
print("q0: Поиск первой границы")
print("q1: Удаление элементов между границами")
print("q2: Завершение работы")
print()
while state != 'q_halt':
    tape_display = []
    for i, cell in enumerate(tape[:len(A) + 5]):
        if i == head:
            tape_display.append(f"[{cell}]")
        else:
            tape_display.append(cell)
    print(f"Шаг {step}: {' '.join(tape_display)} | Состояние: {state}")
    step += 1
    time.sleep(0.3)
    if head >= len(tape) or step > 50:
        state = 'q_halt'
        break
    current_cell = tape[head]
    if state == 'q0':
        if head == start_idx:
            state = 'q1'
            head += 1
        else:
            head += 1
    elif state == 'q1':
        if head == end_idx:
            state = 'q2'
            head += 1
        else:
            tape[head] = '_'
            head += 1
    elif state == 'q2':
        state = 'q_halt'
print("\nМашина Поста завершила работу.")
result = []
for cell in tape:
    if cell != '_' and cell not in ['', ' ']:
        try:
            result.append(int(cell))
        except ValueError:
            pass
print(f"Итоговый массив: {result}")