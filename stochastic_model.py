import numpy as np


def monte_carlo_simulation(
    m,
    pm_mean,
    pn_mean,
    n,
    A,
    v,
    h,
    simulations=5000
):

    hits_list = []
    loss_list = []

    for _ in range(simulations):

        # Random uncertainty
        pm = np.random.normal(pm_mean, 0.05)
        pn = np.random.normal(pn_mean, 0.05)

        # Clamp values between 0 and 1
        pm = np.clip(pm, 0, 1)
        pn = np.clip(pn, 0, 1)

        baseline = m * pm * (1 - pn)

        saturation = max((m * pm * pn) - (n * pn), 0)

        hits = baseline + saturation

        loss = (A / m) * hits * (v / h)

        hits_list.append(hits)
        loss_list.append(loss)

    return {
        "expected_hits": np.mean(hits_list),
        "expected_loss": np.mean(loss_list),
        "hits_distribution": hits_list,
        "loss_distribution": loss_list
    }