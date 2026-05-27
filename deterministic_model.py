import numpy as np

def calculate_hits_per_salvo(m, pm, pn, n):

    # Baseline leakage
    baseline_leakage = m * pm * (1 - pn)

    # Saturation overload
    saturation = max((m * pm * pn) - (n * pn), 0)

    # Total hits
    hits = baseline_leakage + saturation

    return hits, baseline_leakage, saturation


def calculate_total_loss(A, m, hits, v, h):

    loss = (A / m) * hits * (v / h)

    return loss


def calculate_threshold(n, pm):

    return n / pm