import numpy as np

def jsd(p, q):
    p_normalized = [0] * len(p)
    q_normalized = [0] * len(q)
    m = [0] * len(p)
    kl_pm = [0] * len(p)
    kl_qm = [0] * len(q)
    jsd = [0] * len(p)

    for i in range(len(p)):
        p_normalized[i] = p[i] / sum(p)
        q_normalized[i] = q[i] / sum(q)
        m[i] = 0.5 * (p_normalized[i] + q_normalized[i])
        kl_pm[i] = p_normalized[i] * np.log2(p_normalized[i] / m[i]) if p_normalized[i] > 0 else 0
        kl_qm[i] = q_normalized[i] * np.log2(q_normalized[i] / m[i]) if q_normalized[i] > 0 else 0
        jsd[i] = 0.5 * (kl_pm[i] + kl_qm[i])

    return sum(jsd)

P = [0.1, 0.4, 0.5]
Q = [0.2, 0.5, 0.3]
print(jsd(P, Q))