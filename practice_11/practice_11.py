import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from IPython.display import HTML, Image, display
import warnings
warnings.filterwarnings('ignore')


class HarmonySearch:
    def __init__(self, objective_func, bounds, hm_size=10, hmcr=0.95, par=0.3, 
                 bandwidth=0.1, max_iter=100, minimization=True):
        self.objective_func = objective_func
        self.bounds = np.array(bounds)
        self.hm_size = hm_size
        self.hmcr = hmcr
        self.par = par
        self.bandwidth = bandwidth
        self.max_iter = max_iter
        self.minimization = minimization
        
        self.dim = len(bounds)
        self.history = []
        
    def initialize_harmony_memory(self):
        self.HM = np.zeros((self.hm_size, self.dim + 1))
        
        for i in range(self.hm_size):
            harmony = np.zeros(self.dim)
            for j in range(self.dim):
                harmony[j] = np.random.uniform(self.bounds[j, 0], self.bounds[j, 1])
            
            fitness = self.objective_func(harmony)
            self.HM[i, :-1] = harmony
            self.HM[i, -1] = fitness
        
        # Сортировка по качеству (приспособленности)
        if self.minimization:
            self.HM = self.HM[self.HM[:, -1].argsort()]
        else:
            self.HM = self.HM[self.HM[:, -1].argsort()[::-1]]
    
    def improvise_new_harmony(self):
        new_harmony = np.zeros(self.dim)
        
        for i in range(self.dim):
            if np.random.rand() < self.hmcr:
                # Выбор значения из памяти гармоний
                idx = np.random.randint(0, self.hm_size)
                new_harmony[i] = self.HM[idx, i]
                
                # Применение коррекции высоты тона
                if np.random.rand() < self.par:
                    new_harmony[i] += np.random.uniform(-1, 1) * self.bandwidth
                    
                    # Проверка границ
                    if new_harmony[i] < self.bounds[i, 0]:
                        new_harmony[i] = self.bounds[i, 0]
                    elif new_harmony[i] > self.bounds[i, 1]:
                        new_harmony[i] = self.bounds[i, 1]
            else:
                # Случайная генерация
                new_harmony[i] = np.random.uniform(self.bounds[i, 0], self.bounds[i, 1])
        
        return new_harmony
    
    def update_harmony_memory(self, new_harmony):
        new_fitness = self.objective_func(new_harmony)
        
        if self.minimization:
            # Для минимизации: если новая гармония лучше худшей
            if new_fitness < self.HM[-1, -1]:
                self.HM[-1, :-1] = new_harmony
                self.HM[-1, -1] = new_fitness
                # Сортировка
                self.HM = self.HM[self.HM[:, -1].argsort()]
        else:
            # Для максимизации: если новая гармония лучше худшей
            if new_fitness > self.HM[-1, -1]:
                self.HM[-1, :-1] = new_harmony
                self.HM[-1, -1] = new_fitness
                # Сортировка
                self.HM = self.HM[self.HM[:, -1].argsort()[::-1]]
    
    def search(self):
        self.initialize_harmony_memory()
        
        for iteration in range(self.max_iter):
            # Импровизация новой гармонии
            new_harmony = self.improvise_new_harmony()
            
            # Обновление памяти гармоний
            self.update_harmony_memory(new_harmony)
            
            # Сохранение истории для визуализации
            if iteration % 5 == 0:  # Сохраняем каждые 5 итераций
                self.history.append({
                    'iteration': iteration,
                    'best_solution': self.HM[0, :-1].copy(),
                    'best_fitness': self.HM[0, -1],
                    'harmony_memory': self.HM.copy()
                })
        
        # Сохраняем финальный результат
        self.history.append({
            'iteration': self.max_iter,
            'best_solution': self.HM[0, :-1].copy(),
            'best_fitness': self.HM[0, -1],
            'harmony_memory': self.HM.copy()
        })
        
        return self.HM[0, :-1], self.HM[0, -1]


# Пример целевой функции (функция Экли)
def ackley_function(x):
    a = 20
    b = 0.2
    c = 2 * np.pi
    n = len(x)
    
    sum1 = np.sum(x**2)
    sum2 = np.sum(np.cos(c * x))
    
    term1 = -a * np.exp(-b * np.sqrt(sum1 / n))
    term2 = -np.exp(sum2 / n)
    
    return term1 + term2 + a + np.exp(1)


# Функция Растригина
def rastrigin_function(x):
    A = 10
    n = len(x)
    return A * n + np.sum(x**2 - A * np.cos(2 * np.pi * x))


# Функция Сферы
def sphere_function(x):
    return np.sum(x**2)


# Настройка и запуск алгоритма
bounds = [(-5, 5), (-5, 5)]  # Границы для 2D функции
objective_func = ackley_function  # Можно поменять на другую функцию

# Создание экземпляра алгоритма
hs = HarmonySearch(
    objective_func=objective_func,
    bounds=bounds,
    hm_size=15,
    hmcr=0.95,
    par=0.3,
    bandwidth=0.5,
    max_iter=200,
    minimization=True
)

# Выполнение поиска
best_solution, best_fitness = hs.search()

print(f"Лучшее решение: {best_solution}")
print(f"Лучшее значение функции: {best_fitness:.6f}")


# Визуализация
def create_visualization(hs_history, objective_func, bounds):    
    # Создаем сетку для визуализации функции
    x = np.linspace(bounds[0][0], bounds[0][1], 100)
    y = np.linspace(bounds[1][0], bounds[1][1], 100)
    X, Y = np.meshgrid(x, y)
    Z = np.zeros_like(X)
    
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            Z[i, j] = objective_func(np.array([X[i, j], Y[i, j]]))
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # 1. Контурный график с поиском
    contour = ax1.contourf(X, Y, Z, levels=50, cmap='viridis', alpha=0.8)
    ax1.set_xlabel('X1')
    ax1.set_ylabel('X2')
    ax1.set_title('Гармонический поиск в действии')
    ax1.grid(True, alpha=0.3)
    
    # Скаттер-плот для текущих гармоний
    scat = ax1.scatter([], [], c='red', s=50, label='Текущие гармонии', edgecolors='white')
    best_scat = ax1.scatter([], [], c='yellow', s=100, marker='*', 
                           label='Лучшая гармония', edgecolors='black')
    ax1.legend()
    
    # 2. График сходимости
    ax2.set_xlabel('Итерация')
    ax2.set_ylabel('Значение функции')
    ax2.set_title('Сходимость алгоритма')
    ax2.grid(True, alpha=0.3)
    
    convergence_line, = ax2.plot([], [], 'b-', linewidth=2, label='Лучшее значение')
    current_line, = ax2.plot([], [], 'r--', alpha=0.5, label='Текущее значение')
    ax2.legend()
    
    # Подготовка данных для анимации
    iterations = []
    best_values = []
    current_values = []
    
    def init():
        scat.set_offsets(np.empty((0, 2)))
        best_scat.set_offsets(np.empty((0, 2)))
        convergence_line.set_data([], [])
        current_line.set_data([], [])
        return scat, best_scat, convergence_line, current_line
    
    def update(frame):
        data = hs_history[frame]
        iteration = data['iteration']
        
        # Обновление контурного графика
        current_harmonies = data['harmony_memory'][:, :-1]
        best_harmony = data['best_solution']
        
        scat.set_offsets(current_harmonies)
        best_scat.set_offsets([best_harmony])
        
        # Обновление графика сходимости
        iterations.append(iteration)
        best_values.append(data['best_fitness'])
        
        # Текущее среднее значение
        current_avg = np.mean(data['harmony_memory'][:, -1])
        current_values.append(current_avg)
        
        convergence_line.set_data(iterations, best_values)
        current_line.set_data(iterations, current_values)
        
        # Обновление пределов графика
        ax2.relim()
        ax2.autoscale_view()
        
        # Обновление заголовков
        ax1.set_title(f'Гармонический поиск - Итерация {iteration}')
        ax2.set_title(f'Сходимость - Лучшее значение: {data["best_fitness"]:.6f}')
        
        return scat, best_scat, convergence_line, current_line
    
    # Создание анимации
    ani = FuncAnimation(fig, update, frames=len(hs_history),
                       init_func=init, blit=True, interval=200)
    
    plt.tight_layout()
    return ani


# Создание и сохранение анимации
ani = create_visualization(hs.history, objective_func, bounds)

# Сохранение как GIF
gif_path = "harmony_search.gif"
ani.save(gif_path, writer='pillow', fps=10, dpi=100)

print("\nАнимация сохранена как 'harmony_search.gif'")
display(Image(filename=gif_path))