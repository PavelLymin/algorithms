import os

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import Image, display

# --- Параметры ---
np.random.seed(1)
dim = 2
pop_size = 30             # уменьшено для стабильности
bounds = np.array([[-5.12, 5.12],
                   [-5.12, 5.12]])
iters = 60
mov_const = 0.3
exponent = 2.0
eps = 1e-9
force_k = 20.0            # усиление сил притяжения/отталкивания
leader_coeff = 0.6        # сила притяжения к лучшему
initial_noise = 0.3
gif_path = 'visualization.gif'

# --- Целевая функция: Rastrigin (минимизация) ---
def rastrigin(x):
    A = 10.0
    # allow input shape (N, dim) or (dim,)
    arr = np.atleast_2d(x)
    vals = A * arr.shape[-1] + np.sum(arr**2 - A * np.cos(2 * np.pi * arr), axis=-1)
    return vals if vals.shape[0] > 1 else vals[0]

# --- Инициализация ---
def init_population(pop_size, dim, bounds):
    pop = np.zeros((pop_size, dim))
    for d in range(dim):
        pop[:, d] = np.random.uniform(bounds[d,0], bounds[d,1], size=pop_size)
    return pop

# --- Заряды (адаптация для минимизации) ---
def compute_charges(f_vals):
    pop = f_vals.shape[0]
    f_best = f_vals.min()
    shifted = f_vals - f_best
    denom = shifted.sum()
    if denom == 0:
        return np.ones(pop) / pop
    n = dim
    q = np.exp(-n * shifted / (denom + eps))
    q = q / (q.sum() + eps)
    return q

# --- Силы (притяжение/отталкивание) ---
def compute_forces(pop, f_vals, charges, exponent=2.0, k=10.0, best_pos=None):
    pop_size = pop.shape[0]
    forces = np.zeros_like(pop)
    for i in range(pop_size):
        F = np.zeros(dim)
        for j in range(pop_size):
            if i == j:
                continue
            diff = pop[j] - pop[i]
            dist = np.linalg.norm(diff) + eps
            dir_vec = diff / dist
            sign = 1.0 if f_vals[j] < f_vals[i] else -1.0
            # убрали случайный множитель, усилили силой k
            F += sign * k * charges[i] * charges[j] * dir_vec / (dist**exponent + eps)
        # Притяжение к лучшему (если есть)
        if best_pos is not None:
            F += leader_coeff * (best_pos - pop[i])
        forces[i] = F
    return forces

# --- Перемещение ---
def move_population(pop, forces, mov_const, bounds):
    new_pop = pop.copy()
    for i in range(pop.shape[0]):
        Fi = forces[i]
        # не нормируем Fi — величина силы влияет на шаг
        step = mov_const * np.random.rand() * Fi
        new_pop[i] = new_pop[i] + step
        # clip по каждому измерению
        for d in range(dim):
            new_pop[i, d] = np.clip(new_pop[i, d], bounds[d, 0], bounds[d, 1])
    return new_pop

# --- Запуск ---
pop = init_population(pop_size, dim, bounds)
history_positions = [pop.copy()]
best_history = []
best_pos_history = []   # ★ добавлено
best_pos = None
best_val = np.inf

for t in range(iters):
    f_vals = rastrigin(pop)
    idx_best = np.argmin(f_vals)
    # обновляем best_pos перед вычислением сил — но на всякий случай compute_forces умеет работать и без него
    if f_vals[idx_best] < best_val:
      best_val = float(f_vals[idx_best])
      best_pos = pop[idx_best].copy()

    best_history.append(best_val)
    best_pos_history.append(best_pos.copy())   # ★ добавлено


    charges = compute_charges(f_vals)
    forces = compute_forces(pop, f_vals, charges, exponent=exponent, k=force_k, best_pos=best_pos)
    pop = move_population(pop, forces, mov_const, bounds)

    # убывающий шум (уменьшается с итерацией)
    noise_level = initial_noise * (1 - (t / float(iters)))
    pop += noise_level * (np.random.rand(*pop.shape) - 0.5)

    # корректировка по границам (последняя страховка)
    for d in range(dim):
        pop[:, d] = np.clip(pop[:, d], bounds[d, 0], bounds[d, 1])

    history_positions.append(pop.copy())

# --- Контур для фона (Rastrigin) ---
grid_n = 200
x = np.linspace(bounds[0,0], bounds[0,1], grid_n)
y = np.linspace(bounds[1,0], bounds[1,1], grid_n)
X, Y = np.meshgrid(x, y)
Z = rastrigin(np.stack([X, Y], axis=-1))

fig, ax = plt.subplots(figsize=(6,5))
ax.contourf(X, Y, Z, levels=40)
scat = ax.scatter([], [], s=30)
title = ax.text(0.02, 0.95, '', transform=ax.transAxes)
best_point_plot = ax.scatter([], [], c='red', s=90, marker='*')

ax.set_xlim(bounds[0])
ax.set_ylim(bounds[1])
ax.set_xlabel('x')
ax.set_ylabel('y')

def init():
    scat.set_offsets(np.zeros((0,2)))
    best_point_plot.set_offsets(np.zeros((1,2)))
    title.set_text('')
    return scat, best_point_plot, title

def update(frame):
    pts = history_positions[frame]
    scat.set_offsets(pts)

    # безопасный доступ к best_history
    bh = best_history[min(frame, len(best_history)-1)]
    title.set_text(f'Итерации: {frame}, лучшее значение функции = {bh:.4f}')

    # обновление красной точки
    bp = best_pos_history[min(frame, len(best_pos_history)-1)]
    best_point_plot.set_offsets(bp)

    return scat, best_point_plot, title


anim = FuncAnimation(fig, update, frames=len(history_positions), init_func=init, blit=True, interval=100)

# Сохранение GIF (Pillow)
anim.save(gif_path, writer='pillow', fps=10)
plt.close(fig)

# Показываем GIF
display(Image(data=open(gif_path,'rb').read(), width=420))

# График сходимости
plt.figure(figsize=(5,3))
plt.plot(best_history)
plt.xlabel('Итерации')
plt.ylabel('Лучшее значение')
plt.title('График сходимости')
plt.grid(True)
plt.show()

print(f"Найдено лучшее значение: {best_val:.6f} в {best_pos}")
