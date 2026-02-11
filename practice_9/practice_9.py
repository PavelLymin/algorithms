import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from IPython.display import HTML
import matplotlib.cm as cm

class ACCSOptimizer:
    def __init__(self, objective_func, dim=2, pop_size=30, max_iter=100,
                 lower_bound=-2, upper_bound=2, hm_size=5):
        self.objective_func = objective_func
        self.dim = dim
        self.pop_size = pop_size
        self.max_iter = max_iter
        self.lower_bound = lower_bound
        self.upper_bound = upper_bound
        self.hm_size = hm_size

        # Инициализация популяции
        self.population = np.random.uniform(lower_bound, upper_bound, (pop_size, dim))
        self.fitness = np.zeros(pop_size)

        # Сердечная память (Heart Memory)
        self.heart_memory = np.random.uniform(lower_bound, upper_bound, (hm_size, dim))
        self.hm_fitness = np.zeros(hm_size)

        # История для визуализации
        self.history = []

    def evaluate_fitness(self):
        for i in range(self.pop_size):
            self.fitness[i] = self.objective_func(self.population[i])
        for i in range(self.hm_size):
            self.hm_fitness[i] = self.objective_func(self.heart_memory[i])

    def initialize_heart_memory(self):
        # Инициализация сердечной памяти лучшими особями
        all_solutions = np.vstack([self.population, self.heart_memory])
        all_fitness = np.concatenate([self.fitness, self.hm_fitness])

        # Сортировка по качеству (минимизация)
        sorted_indices = np.argsort(all_fitness)
        best_indices = sorted_indices[:self.hm_size]

        self.heart_memory = all_solutions[best_indices]
        self.hm_fitness = all_fitness[best_indices]

    def calculate_cgf(self, fitness):
        # Расчет коронарного фактора роста (Coronary Growth Factor)
        min_fit = np.min(fitness)
        max_fit = np.max(fitness)
        if max_fit == min_fit:
            return np.ones_like(fitness)
        return 1 - (fitness - min_fit) / (max_fit - min_fit)

    def global_search(self, cgf):
        new_population = np.copy(self.population)

        for i in range(self.pop_size):
            if np.random.random() < cgf[i]:
                # Глобальный поиск - движение к центру популяции
                center = np.mean(self.population, axis=0)
                r1, r2 = np.random.random(), np.random.random()
                new_population[i] = self.population[i] + r1 * (center - self.population[i]) * r2
            else:
                r = np.random.random(self.dim)
                new_population[i] = self.lower_bound + r * (self.upper_bound - self.lower_bound)

        return new_population

    def local_search(self, cgf):
        new_population = np.copy(self.population)

        for i in range(self.pop_size):
            if np.random.random() < cgf[i]:
                # Локальный поиск вокруг лучших решений
                best_idx = np.argmin(self.hm_fitness)
                best_solution = self.heart_memory[best_idx]

                # Случайное изменение вокруг лучшего решения
                r = np.random.normal(0, 0.1, self.dim)
                new_population[i] = best_solution + r * (1 - cgf[i])
            else:
                # Интенсивный локальный поиск
                r = np.random.normal(0, 0.05, self.dim)
                new_population[i] = self.population[i] + r

        # Ограничение границами
        new_population = np.clip(new_population, self.lower_bound, self.upper_bound)
        return new_population

    def update_heart_memory(self):
        # Объединяем текущую популяцию и сердечную память
        all_solutions = np.vstack([self.population, self.heart_memory])
        all_fitness = np.concatenate([self.fitness, self.hm_fitness])

        # Выбираем лучшие решения
        sorted_indices = np.argsort(all_fitness)
        best_indices = sorted_indices[:self.hm_size]

        self.heart_memory = all_solutions[best_indices]
        self.hm_fitness = all_fitness[best_indices]

    def optimize(self):
        self.evaluate_fitness()
        self.initialize_heart_memory()

        for iteration in range(self.max_iter):
            # Сохраняем текущее состояние для визуализации
            self.history.append(self.population.copy())

            # Расчет CGF
            cgf = self.calculate_cgf(self.fitness)

            # Глобальный поиск
            if iteration < self.max_iter * 0.7:  # 70% времени - глобальный поиск
                self.population = self.global_search(cgf)
            else:  # 30% времени - локальный поиск
                self.population = self.local_search(cgf)

            self.evaluate_fitness()
            self.update_heart_memory()

            if iteration % 20 == 0:
                best_fitness = np.min(self.hm_fitness)

        # Сохраняем финальное состояние
        self.history.append(self.population.copy())

        best_idx = np.argmin(self.hm_fitness)
        return self.heart_memory[best_idx], self.hm_fitness[best_idx]

# Тестовая функция (сфера)
def sphere_function(x):
    return np.sum(x**2)

# Функция Растригина
def rastrigin_function(x):
    A = 10
    return A * len(x) + np.sum(x**2 - A * np.cos(2 * np.pi * x))

# Создание анимации
def create_animation(optimizer, func_name="Sphere"):
    fig, ax = plt.subplots(figsize=(10, 8))

    # Сетка для отображения функции
    x = np.linspace(optimizer.lower_bound, optimizer.upper_bound, 100)
    y = np.linspace(optimizer.lower_bound, optimizer.upper_bound, 100)
    X, Y = np.meshgrid(x, y)

    if func_name == "Sphere":
        Z = X**2 + Y**2
    else:  # Rastrigin
        Z = 20 + (X**2 - 10*np.cos(2*np.pi*X)) + (Y**2 - 10*np.cos(2*np.pi*Y))

    # Контурный график функции
    contour = ax.contourf(X, Y, Z, levels=50, alpha=0.5, cmap='viridis')
    plt.colorbar(contour, ax=ax)

    # Начальная популяция
    scatter = ax.scatter([], [], c='red', s=50, alpha=0.7, label='Капилляры')
    best_scatter = ax.scatter([], [], c='blue', s=100, marker='*', label='Лучшие решения')

    ax.set_xlim(optimizer.lower_bound, optimizer.upper_bound)
    ax.set_ylim(optimizer.lower_bound, optimizer.upper_bound)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title(f'Алгоритм ACCS - {func_name} Function')
    ax.legend()
    ax.grid(True, alpha=0.3)

    def animate(frame):
        if frame >= len(optimizer.history):
            frame = len(optimizer.history) - 1

        current_pop = optimizer.history[frame]

        # Обновляем позиции капилляров
        scatter.set_offsets(current_pop)

        # Показываем лучшие решения из сердечной памяти
        if frame < len(optimizer.history) - 1:
            best_idx = np.argmin(optimizer.hm_fitness)
            best_pos = optimizer.heart_memory[best_idx]
            best_scatter.set_offsets([best_pos])

        ax.set_title(f'Алгоритм ACCS - {func_name} Function\nИтерация: {frame}/{len(optimizer.history)-1}')

        return scatter, best_scatter

    anim = FuncAnimation(fig, animate, frames=len(optimizer.history),
                        interval=200, blit=True, repeat=True)

    plt.close()
    return anim

accs_sphere = ACCSOptimizer(sphere_function, dim=2, pop_size=25, max_iter=50)
best_solution, best_fitness = accs_sphere.optimize()

anim_sphere = create_animation(accs_sphere, "Sphere")

# Тест на функции Растригина
accs_rastrigin = ACCSOptimizer(rastrigin_function, dim=2, pop_size=30, max_iter=80)
best_solution_rast, best_fitness_rast = accs_rastrigin.optimize()

# Создание анимации для функции Растригина
anim_rastrigin = create_animation(accs_rastrigin, "Rastrigin")

# Сохранение GIF
anim_sphere.save('accs_sphere.gif', writer='pillow', fps=5)
anim_rastrigin.save('accs_rastrigin.gif', writer='pillow', fps=5)

# Отображение результатов
print("\nРезультаты:")
print(f"Функция Сферы - финальная приспособленность: {best_fitness:.6f}")
print(f"Функция Растригина - финальная приспособленность: {best_fitness_rast:.6f}")

print("\nОтображение анимаций...")
HTML(anim_sphere.to_jshtml())