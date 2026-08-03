"""Chart generation for the tournament: cooperation heatmap + population share plot.

Both functions save a PNG to disk (suitable for embedding in a GitHub
README) rather than calling plt.show(), since this project is meant to run
non-interactively from the command line.
"""

import os

import matplotlib
matplotlib.use("Agg")  # render to file only, no GUI window needed
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_cooperation_heatmap(match_results, strategy_names, output_path, title):
    """Heatmap of cooperation rate: row strategy's cooperation rate vs. column opponent."""
    matrix = pd.DataFrame(index=strategy_names, columns=strategy_names, dtype=float)
    for name_a in strategy_names:
        for name_b in strategy_names:
            matrix.loc[name_a, name_b] = match_results[(name_a, name_b)]["coop_rate_a"]

    plt.figure(figsize=(9, 7))
    sns.heatmap(
        matrix,
        annot=True,
        fmt=".2f",
        cmap="RdYlGn",
        vmin=0,
        vmax=1,
        cbar_kws={"label": "Cooperation Rate"},
    )
    plt.title(title)
    plt.xlabel("Opponent")
    plt.ylabel("Strategy (cooperation rate shown)")
    plt.tight_layout()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()


def plot_population_share(history_df, output_path, title):
    """Line chart of each strategy's population share over generations."""
    plt.figure(figsize=(10, 6))
    for column in history_df.columns:
        plt.plot(history_df.index, history_df[column], label=column, linewidth=2)

    plt.xlabel("Generation")
    plt.ylabel("Population Share")
    plt.title(title)
    plt.ylim(0, 1)
    plt.legend(loc="center left", bbox_to_anchor=(1.0, 0.5))
    plt.tight_layout()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()
