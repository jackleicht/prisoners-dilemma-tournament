"""Evolutionary (replicator dynamics) simulation for strategy population share.

This mirrors the "ecological" follow-up Axelrod ran after his original 1984
tournament: instead of one-off matches, imagine a large population made up
of all 8 strategies in some proportion. Each generation, every strategy's
population share grows or shrinks based on how well it scored *against the
current population mix* relative to the population's average score. Strong
strategies gain share; weak ones shrink toward extinction.

The per-round payoff of strategy A vs strategy B is computed once up front
from a round-robin tournament (averaged over several trials, since
strategies like Random and Generous Tit-for-Tat are stochastic). That fixed
payoff matrix is then reused for every generation, which is exactly what
Axelrod did for his ecological simulation: the pairwise outcomes don't
change, only the population weights do.
"""

import pandas as pd

from engine import run_round_robin


def build_average_payoff_matrix(strategy_classes, rounds=200, noise=0.0, trials=10):
    """Average per-round payoff of A vs B over several round-robin trials.

    Returns a DataFrame indexed and columned by strategy name, where
    matrix.loc[a, b] is strategy a's average score-per-round against b.
    """
    names = [cls.name for cls in strategy_classes]
    matrix = pd.DataFrame(0.0, index=names, columns=names)

    for _ in range(trials):
        match_results, _ = run_round_robin(strategy_classes, rounds=rounds, noise=noise)
        for (name_a, name_b), result in match_results.items():
            matrix.loc[name_a, name_b] += result["score_a"] / rounds

    return matrix / trials


def run_evolutionary_simulation(strategy_classes, generations=100, rounds=200, noise=0.0, trials=10):
    """Simulate population share of each strategy over time.

    Returns a DataFrame with one row per generation (0 = initial state) and
    one column per strategy name, holding that strategy's population share.
    """
    names = [cls.name for cls in strategy_classes]
    payoff_matrix = build_average_payoff_matrix(strategy_classes, rounds=rounds, noise=noise, trials=trials)

    shares = pd.Series(1.0 / len(names), index=names)
    history = [shares.copy()]

    for _ in range(generations):
        # Expected payoff of each strategy when facing the current population mix.
        fitness = payoff_matrix.dot(shares)
        average_fitness = (fitness * shares).sum()

        shares = shares * fitness / average_fitness
        shares = shares / shares.sum()  # guard against floating point drift
        history.append(shares.copy())

    history_df = pd.DataFrame(history)
    history_df.index.name = "generation"
    return history_df
