import matplotlib.pyplot as plt
import numpy as np

from deterministic_model import calculate_hits_per_salvo


def generate_saturation_graph(pm, pn, n):

    m_values = np.arange(1, 101)

    hits_values = []

    for m in m_values:

        hits, _, _ = calculate_hits_per_salvo(
            m,
            pm,
            pn,
            n
        )

        hits_values.append(hits)

    threshold = n / pm

    fig, ax = plt.subplots(figsize=(14, 7))

    # Main curve
    ax.plot(
        m_values,
        hits_values,
        linewidth=4,
        label="Hits per Salvo"
    )

    # Threshold
    ax.axvline(
        threshold,
        linestyle="--",
        linewidth=3,
        label=f"Saturation Threshold = {threshold:.2f}"
    )

    # Small salvo region
    ax.axvspan(
        0,
        threshold,
        alpha=0.2,
        label="Small-Salvo Regime"
    )

    # Large salvo region
    ax.axvspan(
        threshold,
        100,
        alpha=0.2,
        label="Large-Salvo Regime"
    )

    # Labels
    ax.set_title(
        "India Air Defence Saturation Model",
        fontsize=18,
        fontweight='bold'
    )

    ax.set_xlabel(
        "Salvo Size (m)",
        fontsize=14
    )

    ax.set_ylabel(
        "Hits per Salvo",
        fontsize=14
    )

    # Annotation
    ax.annotate(
        "Battery Saturation Begins",
        xy=(threshold, max(hits_values)/2),
        xytext=(threshold+10, max(hits_values)/2 + 3),
        arrowprops=dict(arrowstyle="->")
    )

    ax.legend()

    ax.grid(True)

    return fig