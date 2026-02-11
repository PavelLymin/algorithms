import math
import random
from dataclasses import dataclass
from typing import List

@dataclass
class LillieforsResult:
    statistic: float   # наблюдаемая D
    p_value: float     # приближённое p-value
    n: int
    simulations: int

    def __str__(self):
        return (f"LillieforsResult(statistic: {self.statistic:.6f}, "
                f"pValue: {self.p_value:.6f}, n: {self.n}, "
                f"simulations: {self.simulations})")


# Основная функция
def lilliefors_test(sample: List[float], simulations: int = 5000, rng_seed: int = None):
    if not sample:
        raise ValueError("sample must not be empty")

    n = len(sample)
    mean = _mean(sample)
    std = _std(sample, mean)

    if std == 0.0:
        return LillieforsResult(0.0, 1.0, n, simulations)

    observed_D = _ks_statistic_against_normal(sample, mean, std)

    rng = random.Random(rng_seed)

    count_GE = 0
    for _ in range(simulations):
        # симуляция стандартной нормали
        sim_sample = [_normal_random(rng) for _ in range(n)]

        sim_mean = _mean(sim_sample)
        sim_std = _std(sim_sample, sim_mean)

        if sim_std == 0.0:
            sim_D = 0.0
        else:
            sim_D = _ks_statistic_against_normal(sim_sample, sim_mean, sim_std)

        if sim_D >= observed_D:
            count_GE += 1

    p_value = (count_GE + 1) / (simulations + 1)  # корректировка, как в Dart

    return LillieforsResult(observed_D, p_value, n, simulations)

def _mean(xs: List[float]):
    return sum(xs) / len(xs)


def _std(xs: List[float], mean: float):
    if len(xs) <= 1:
        return 0.0
    return math.sqrt(sum((x - mean)**2 for x in xs) / (len(xs) - 1))


def _ks_statistic_against_normal(sample: List[float], mean: float, std: float):
    sorted_sample = sorted(sample)
    n = len(sorted_sample)
    max_diff = 0.0

    for i, x in enumerate(sorted_sample):
        fn1 = (i + 1) / n
        fn0 = i / n
        z = (x - mean) / std
        fx = _normal_cdf(z)

        diff1 = abs(fn1 - fx)
        diff0 = abs(fn0 - fx)

        if diff1 > max_diff:
            max_diff = diff1
        if diff0 > max_diff:
            max_diff = diff0

    return max_diff


def _normal_cdf(x: float):
    return 0.5 * (1.0 + _erf(x / math.sqrt(2)))


# Предположение Абрамовица–Стунига для erf
def _erf(x: float):
    sign = 1 if x >= 0 else -1
    x = abs(x)

    a1 = 0.254829592
    a2 = -0.284496736
    a3 = 1.421413741
    a4 = -1.453152027
    a5 = 1.061405429
    p = 0.3275911

    t = 1.0 / (1.0 + p * x)

    poly = (((a5 * t + a4) * t + a3) * t + a2) * t + a1
    y = 1.0 - poly * math.exp(-x * x)

    return sign * y


# Box–Muller normal sampler
def _normal_random(rng: random.Random):
    while True:
        u1 = rng.random()
        u2 = rng.random()
        if u1 > 0:
            break
    r = math.sqrt(-2.0 * math.log(u1))
    theta = 2.0 * math.pi * u2
    return r * math.cos(theta)

if __name__ == "__main__":
    data = [1.2, 0.9, 1.0, 1.3, 0.7, 0.1, 1.5, 1.1, 1.0, 1.2]
    result = lilliefors_test(data, simulations=5000)
    print(result)
