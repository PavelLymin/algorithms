import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML, Image, display
from matplotlib.patches import Circle, ConnectionPatch
import random
import math

class EagleStrategy:
    def __init__(self, func, bounds, n_eagles=20, n_iterations=100):
        self.func = func
        self.bounds = bounds
        self.n_eagles = n_eagles
        self.n_iterations = n_iterations
        self.dim = len(bounds)
        
        # Инициализация популяции
        self.positions = np.random.uniform(
            low=[b[0] for b in bounds],
            high=[b[1] for b in bounds],
            size=(n_eagles, self.dim)
        )
        
        # Расчет значений функции
        self.values = np.array([func(p) for p in self.positions])
        
        # Лучшие значения
        self.best_position = self.positions[np.argmin(self.values)]
        self.best_value = np.min(self.values)
        
        # История для анимации
        self.history = {
            'positions': [],
            'best_positions': [],
            'best_values': []
        }
        
    def levy_flight(self, L=1.0, beta=1.5):
        """Шаг Леви для глобального поиска"""
        sigma = (math.gamma(1 + beta) * math.sin(math.pi * beta / 2) /
                (math.gamma((1 + beta) / 2) * beta * 2 ** ((beta - 1) / 2))) ** (1 / beta)
        
        u = np.random.normal(0, sigma, size=self.dim)
        v = np.random.normal(0, 1, size=self.dim)
        step = u / (np.abs(v) ** (1 / beta))
        
        return L * step
    
    def local_search(self, position, radius=0.1):
        """Локальный поиск вокруг текущей позиции"""
        n_candidates = 10
        candidates = []
        
        for _ in range(n_candidates):
            candidate = position + np.random.uniform(-radius, radius, size=self.dim)
            
            # Ограничение границами
            for d in range(self.dim):
                candidate[d] = np.clip(candidate[d], self.bounds[d][0], self.bounds[d][1])
            
            candidates.append(candidate)
        
        # Выбор лучшего кандидата
        candidate_values = [self.func(c) for c in candidates]
        best_idx = np.argmin(candidate_values)
        
        return candidates[best_idx], candidate_values[best_idx]
    
    def optimize(self):
        """Основной алгоритм оптимизации"""
        # Сохранение начального состояния
        self.history['positions'].append(self.positions.copy())
        self.history['best_positions'].append(self.best_position.copy())
        self.history['best_values'].append(self.best_value)
        
        for iteration in range(self.n_iterations):
            new_positions = self.positions.copy()
            new_values = self.values.copy()
            
            for i in range(self.n_eagles):
                # Фаза глобального поиска (полет Леви)
                if np.random.random() < 0.5:
                    step = self.levy_flight(L=0.1)
                    candidate = self.positions[i] + step
                    
                    # Ограничение границами
                    for d in range(self.dim):
                        candidate[d] = np.clip(candidate[d], 
                                             self.bounds[d][0], 
                                             self.bounds[d][1])
                    
                    candidate_value = self.func(candidate)
                    
                    if candidate_value < self.values[i]:
                        new_positions[i] = candidate
                        new_values[i] = candidate_value
                
                # Фаза локального поиска
                else:
                    candidate, candidate_value = self.local_search(
                        self.positions[i], 
                        radius=0.05 * (1 - iteration/self.n_iterations)
                    )
                    
                    if candidate_value < self.values[i]:
                        new_positions[i] = candidate
                        new_values[i] = candidate_value
            
            # Обновление позиций и значений
            self.positions = new_positions
            self.values = new_values
            
            # Обновление лучшего решения
            current_best_idx = np.argmin(self.values)
            current_best_value = self.values[current_best_idx]
            
            if current_best_value < self.best_value:
                self.best_value = current_best_value
                self.best_position = self.positions[current_best_idx].copy()
            
            # Сохранение истории
            self.history['positions'].append(self.positions.copy())
            self.history['best_positions'].append(self.best_position.copy())
            self.history['best_values'].append(self.best_value)
    
    def create_animation(self, output_path="eagle_strategy.gif"):
        """Создание анимации на координатной плоскости"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Создание сетки для контуров функции
        x = np.linspace(self.bounds[0][0], self.bounds[0][1], 100)
        y = np.linspace(self.bounds[1][0], self.bounds[1][1], 100)
        X, Y = np.meshgrid(x, y)
        
        # Вычисление значений функции
        Z = np.zeros_like(X)
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                Z[i, j] = self.func([X[i, j], Y[i, j]])
        
        # Настройка графика
        ax.set_xlim(self.bounds[0])
        ax.set_ylim(self.bounds[1])
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_title('Eagle Strategy - Сходимость особей к лучшей точке')
        
        # Отображение контуров функции
        contour = ax.contourf(X, Y, Z, levels=50, alpha=0.3, cmap='coolwarm')
        ax.contour(X, Y, Z, levels=20, colors='black', alpha=0.2, linewidths=0.5)
        
        # Отметка целевой точки (оптимум функции)
        target_point = [0, 0]  # Для функции сферы минимум в (0,0)
        ax.plot(target_point[0], target_point[1], 'gX', markersize=15, 
                markeredgewidth=2, label='Целевая точка (оптимум)')
        
        # Инициализация графических элементов
        # Особей показываем как точки с хвостами
        eagles_scatter = ax.scatter([], [], c='blue', s=50, alpha=0.7, 
                                   label='Особи (орлы)')
        best_eagle_scatter = ax.scatter([], [], c='red', s=300, 
                                       marker='*', edgecolors='gold', 
                                       linewidth=2, label='Лучшая особь')
        
        # Линии, показывающие движение к лучшей особи
        connection_lines = []
        for _ in range(self.n_eagles):
            line, = ax.plot([], [], 'r--', alpha=0.3, linewidth=1)
            connection_lines.append(line)
        
        # Область сходимости
        convergence_circle = Circle((0, 0), 0.1, fill=False, 
                                   linestyle='-', color='green', 
                                   alpha=0.5, linewidth=2, visible=False,
                                   label='Область сходимости')
        ax.add_patch(convergence_circle)
        
        # Текстовая информация
        info_text = ax.text(0.02, 0.98, '', transform=ax.transAxes,
                           verticalalignment='top', fontsize=10,
                           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        ax.legend(loc='upper left')
        
        def init():
            """Инициализация анимации"""
            eagles_scatter.set_offsets(np.empty((0, 2)))
            best_eagle_scatter.set_offsets(np.empty((0, 2)))
            
            for line in connection_lines:
                line.set_data([], [])
            
            convergence_circle.set_visible(False)
            info_text.set_text('')
            
            return [eagles_scatter, best_eagle_scatter, *connection_lines, info_text, convergence_circle]
        
        def update(frame):
            """Обновление кадра анимации"""
            positions = self.history['positions'][frame]
            best_position = self.history['best_positions'][frame]
            
            # Обновление позиций особей
            eagles_scatter.set_offsets(positions)
            
            # Обновление лучшей особи
            best_eagle_scatter.set_offsets([best_position])
            
            # Обновление линий, соединяющих особей с лучшей точкой
            for i, line in enumerate(connection_lines):
                if i < len(positions):
                    line.set_data([positions[i][0], best_position[0]], 
                                 [positions[i][1], best_position[1]])
                else:
                    line.set_data([], [])
            
            # Расчет среднего расстояния до лучшей точки
            distances = []
            for pos in positions:
                dist = np.sqrt((pos[0] - best_position[0])**2 + (pos[1] - best_position[1])**2)
                distances.append(dist)
            
            avg_distance = np.mean(distances)
            
            # Показываем область сходимости, когда особи достаточно близко
            if avg_distance < 0.5:
                convergence_circle.center = best_position
                convergence_circle.radius = 0.1
                convergence_circle.set_visible(True)
            
            # Обновление текстовой информации
            info_text.set_text(
                f'Итерация: {frame}\n'
                f'Лучшее значение: {self.history["best_values"][frame]:.6f}\n'
                f'Лучшая точка: ({best_position[0]:.3f}, {best_position[1]:.3f})\n'
                f'Ср. расстояние до лучшей: {avg_distance:.3f}\n'
                f'Целевая точка: ({target_point[0]}, {target_point[1]})\n'
                f'Расстояние до цели: {np.linalg.norm(best_position - target_point):.3f}'
            )
            
            # Изменение цвета точек в зависимости от расстояния до лучшей
            colors = []
            for pos in positions:
                dist_to_best = np.sqrt((pos[0] - best_position[0])**2 + (pos[1] - best_position[1])**2)
                # Близкие особи - синие, дальние - красные
                if dist_to_best < avg_distance:
                    colors.append('blue')
                else:
                    colors.append('red')
            
            eagles_scatter.set_color(colors)
            
            # Динамическое изменение размера точек
            sizes = []
            for pos in positions:
                dist_to_best = np.sqrt((pos[0] - best_position[0])**2 + (pos[1] - best_position[1])**2)
                # Чем ближе к лучшей, тем больше точка
                size = 50 + 100 * max(0, 1 - dist_to_best/2)
                sizes.append(size)
            
            eagles_scatter.set_sizes(sizes)
            
            # Добавляем стрелки к последним кадрам для наглядности движения
            if frame > 0 and frame == len(self.history['positions']) - 1:
                # Показываем конечные векторы движения
                for i, pos in enumerate(positions):
                    if i < len(self.history['positions'][frame-1]):
                        prev_pos = self.history['positions'][frame-1][i]
                        dx = pos[0] - prev_pos[0]
                        dy = pos[1] - prev_pos[1]
                        
                        # Рисуем стрелку, если движение было значительным
                        if abs(dx) > 0.01 or abs(dy) > 0.01:
                            ax.arrow(prev_pos[0], prev_pos[1], dx, dy, 
                                    head_width=0.05, head_length=0.1, 
                                    fc='orange', ec='orange', alpha=0.5)
            
            return [eagles_scatter, best_eagle_scatter, *connection_lines, info_text, convergence_circle]
        
        # Создание анимации
        ani = FuncAnimation(
            fig, update, 
            frames=min(len(self.history['positions']), self.n_iterations),
            init_func=init, 
            blit=False,
            interval=200,
            repeat=False
        )
        
        # Сохранение анимации
        ani.save(output_path, writer='pillow', fps=5, dpi=100)
        plt.close(fig)
        
        print(f"Анимация сохранена как {output_path}")
        
        return ani

# Функции для тестирования
def sphere_function(x):
    """Функция сферы - минимум в (0,0)"""
    return sum(x_i**2 for x_i in x)

def rastrigin_function(x):
    """Функция Растригина - много локальных минимумов, глобальный в (0,0)"""
    A = 10
    return A * len(x) + sum(x_i**2 - A * np.cos(2 * np.pi * x_i) for x_i in x)

# Главная программа
if __name__ == "__main__":
    # Параметры оптимизации
    bounds = [(-5, 5), (-5, 5)]  # 2D пространство поиска
    n_eagles = 20
    n_iterations = 60
    
    print("Запуск стратегии орла...")
    print("="*50)
    
    # Создание и запуск оптимизации
    es = EagleStrategy(
        func=sphere_function,
        bounds=bounds,
        n_eagles=n_eagles,
        n_iterations=n_iterations
    )
    
    # Запуск оптимизации
    es.optimize()
    
    # Вывод результатов
    print("\nРезультаты оптимизации:")
    print("-"*30)
    print(f"Лучшая найденная точка: ({es.best_position[0]:.6f}, {es.best_position[1]:.6f})")
    print(f"Лучшее значение функции: {es.best_value:.10f}")
    print(f"Расстояние до целевой точки (0,0): {np.linalg.norm(es.best_position):.6f}")
    print(f"Количество итераций: {n_iterations}")
    print(f"Количество особей: {n_eagles}")
    
    # Создание анимации
    print("\nСоздание анимации...")
    gif_path = "eagle_strategy_convergence.gif"
    ani = es.create_animation(output_path=gif_path)
    
    # Отображение анимации
    display(Image(filename=gif_path))
    
    # Дополнительная визуализация конечного состояния
    print("\nВизуализация конечного состояния:")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # 1. Финальное расположение особей
    final_positions = es.history['positions'][-1]
    best_position = es.history['best_positions'][-1]
    
    # Сетка для контуров
    x = np.linspace(bounds[0][0], bounds[0][1], 100)
    y = np.linspace(bounds[1][0], bounds[1][1], 100)
    X, Y = np.meshgrid(x, y)
    Z = np.zeros_like(X)
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            Z[i, j] = sphere_function([X[i, j], Y[i, j]])
    
    # График 1: Финальное состояние
    ax1.contourf(X, Y, Z, levels=50, alpha=0.3, cmap='coolwarm')
    ax1.scatter(final_positions[:, 0], final_positions[:, 1], 
               c='blue', s=100, alpha=0.7, label='Особи')
    ax1.scatter(best_position[0], best_position[1], 
               c='red', s=400, marker='*', edgecolors='gold', 
               linewidth=2, label='Лучшая особь')
    ax1.plot(0, 0, 'gX', markersize=15, markeredgewidth=2, 
            label='Целевая точка (0,0)')
    
    # Линии к лучшей особи
    for pos in final_positions:
        ax1.plot([pos[0], best_position[0]], [pos[1], best_position[1]], 
                'r--', alpha=0.2, linewidth=0.5)
    
    ax1.set_xlim(bounds[0])
    ax1.set_ylim(bounds[1])
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.set_title(f'Финальное состояние (Итерация {n_iterations})')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 2. Траектории движения к лучшей точке
    ax2.set_xlim(bounds[0])
    ax2.set_ylim(bounds[1])
    
    # Рисуем траектории нескольких случайных особей
    sample_indices = np.random.choice(range(n_eagles), size=min(5, n_eagles), replace=False)
    colors = ['red', 'blue', 'green', 'purple', 'orange']
    
    for idx, color in zip(sample_indices, colors):
        trajectory_x = []
        trajectory_y = []
        
        for frame in range(len(es.history['positions'])):
            if idx < len(es.history['positions'][frame]):
                pos = es.history['positions'][frame][idx]
                trajectory_x.append(pos[0])
                trajectory_y.append(pos[1])
        
        ax2.plot(trajectory_x, trajectory_y, color=color, alpha=0.6, 
                linewidth=2, label=f'Особь {idx+1}')
        
        # Начальная точка
        ax2.scatter(trajectory_x[0], trajectory_y[0], color=color, s=100, 
                   marker='o', edgecolors='black', linewidth=1)
        
        # Конечная точка
        ax2.scatter(trajectory_x[-1], trajectory_y[-1], color=color, s=150, 
                   marker='s', edgecolors='black', linewidth=1)
    
    # Целевая и лучшая точки
    ax2.plot(0, 0, 'gX', markersize=15, markeredgewidth=2, 
            label='Целевая точка')
    ax2.scatter(best_position[0], best_position[1], 
               c='gold', s=300, marker='*', edgecolors='red', 
               linewidth=2, label='Лучшая точка')
    
    ax2.set_xlabel('X')
    ax2.set_ylabel('Y')
    ax2.set_title('Траектории движения особей')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Вывод статистики сходимости
    print("\nСтатистика сходимости:")
    print("-"*30)
    
    # Расстояния на каждой итерации
    distances_to_target = []
    distances_to_best = []
    
    for i in range(len(es.history['best_positions'])):
        # Расстояние до целевой точки
        dist_to_target = np.linalg.norm(es.history['best_positions'][i])
        distances_to_target.append(dist_to_target)
        
        # Среднее расстояние особей до лучшей точки
        if i < len(es.history['positions']):
            positions = es.history['positions'][i]
            best_pos = es.history['best_positions'][i]
            distances = [np.linalg.norm(p - best_pos) for p in positions]
            avg_dist = np.mean(distances)
            distances_to_best.append(avg_dist)
    
    print(f"Начальное расстояние до цели: {distances_to_target[0]:.4f}")
    print(f"Финальное расстояние до цели: {distances_to_target[-1]:.6f}")
    print(f"Улучшение: {distances_to_target[0] - distances_to_target[-1]:.4f}")
    print(f"Начальное ср. расстояние до лучшей: {distances_to_best[0]:.4f}")
    print(f"Финальное ср. расстояние до лучшей: {distances_to_best[-1]:.6f}")
    
    # График сходимости
    fig, ax = plt.subplots(figsize=(10, 6))
    
    iterations = list(range(len(distances_to_target)))
    ax.plot(iterations, distances_to_target, 'b-', linewidth=2, 
            label='Расстояние до цели')
    ax.plot(iterations, distances_to_best, 'r-', linewidth=2, 
            label='Ср. расстояние до лучшей особи')
    
    ax.set_xlabel('Итерация')
    ax.set_ylabel('Расстояние')
    ax.set_title('Сходимость стратегии орла')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.show()