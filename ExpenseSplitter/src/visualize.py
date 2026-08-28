"""Optional bar chart visualization of net balances (requires matplotlib)."""

from typing import Dict


def plot_balances(balances: Dict[str, float], output_path: str = "balances.png") -> str:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError(
            "matplotlib is not installed. Run: pip install matplotlib"
        )

    names = list(balances.keys())
    values = list(balances.values())
    colors = ["#2e7d32" if v >= 0 else "#c62828" for v in values]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(names, values, color=colors)
    plt.axhline(0, color="black", linewidth=0.8)
    plt.ylabel("Net Balance (+ owed to them, - they owe)")
    plt.title("Group Expense Balances")

    for bar, value in zip(bars, values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            f"{value:.2f}",
            ha="center",
            va="bottom" if value >= 0 else "top",
        )

    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    return output_path
