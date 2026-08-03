"""End-to-end runner for the Iterated Prisoner's Dilemma tournament.

Runs, in order:
  1. A round-robin tournament under perfect conditions (no noise).
  2. The same round-robin under noisy conditions (default 5% error rate).
  3. A comparison of how Tit-for-Tat and Generous Tit-for-Tat rank in each.
  4. A cooperation-rate heatmap for each condition.
  5. A population-based evolutionary simulation over many generations.

All results (CSVs, PNGs, a text summary) are written to outputs/.

Usage:
    python main.py
    python main.py --rounds 300 --noise 0.1 --generations 150
"""

import argparse
import os
import random

import pandas as pd

from engine import ranking, run_round_robin
from evolution import run_evolutionary_simulation
from strategies import ALL_STRATEGIES
from visualize import plot_cooperation_heatmap, plot_population_share

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")


def parse_args():
    parser = argparse.ArgumentParser(description="Run the Iterated Prisoner's Dilemma tournament.")
    parser.add_argument("--rounds", type=int, default=200, help="Rounds per match (default: 200)")
    parser.add_argument("--noise", type=float, default=0.05, help="Error rate for the noisy tournament (default: 0.05)")
    parser.add_argument("--generations", type=int, default=100, help="Generations for the evolutionary simulation (default: 100)")
    parser.add_argument("--trials", type=int, default=10, help="Round-robins averaged per evolutionary payoff matrix (default: 10)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed, for reproducible results (default: 42). Use --seed -1 for a fresh random run each time.")
    return parser.parse_args()


def save_ranking_csv(total_scores, path):
    df = pd.DataFrame(ranking(total_scores), columns=["strategy", "total_score"])
    df.to_csv(path, index=False)
    return df


def print_ranking(title, df):
    print(f"\n{title}")
    print("-" * len(title))
    for place, row in enumerate(df.itertuples(), start=1):
        print(f"{place}. {row.strategy:<28} {row.total_score:>8.1f}")


def main():
    args = parse_args()
    if args.seed != -1:
        random.seed(args.seed)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    strategy_names = [cls.name for cls in ALL_STRATEGIES]

    print(f"Running round-robin tournament: {len(ALL_STRATEGIES)} strategies, {args.rounds} rounds/match")

    # --- 1. Perfect conditions (no noise) ---
    clean_results, clean_totals = run_round_robin(ALL_STRATEGIES, rounds=args.rounds, noise=0.0)
    clean_df = save_ranking_csv(clean_totals, os.path.join(OUTPUT_DIR, "tournament_results_no_noise.csv"))
    print_ranking("Ranking - No Noise (perfect conditions)", clean_df)

    # --- 2. Noisy conditions ---
    noisy_results, noisy_totals = run_round_robin(ALL_STRATEGIES, rounds=args.rounds, noise=args.noise)
    noisy_df = save_ranking_csv(noisy_totals, os.path.join(OUTPUT_DIR, f"tournament_results_noisy.csv"))
    print_ranking(f"Ranking - Noisy ({args.noise:.0%} error rate)", noisy_df)

    # --- 3. Compare Tit-for-Tat vs. Generous Tit-for-Tat across conditions ---
    clean_rank = {row.strategy: place for place, row in enumerate(clean_df.itertuples(), start=1)}
    noisy_rank = {row.strategy: place for place, row in enumerate(noisy_df.itertuples(), start=1)}
    print("\nTit-for-Tat vs. Generous Tit-for-Tat")
    print("-" * 37)
    print(f"{'Tit-for-Tat':<24} rank {clean_rank['Tit-for-Tat']} (no noise) -> rank {noisy_rank['Tit-for-Tat']} (noisy)")
    print(f"{'Generous Tit-for-Tat':<24} rank {clean_rank['Generous Tit-for-Tat']} (no noise) -> rank {noisy_rank['Generous Tit-for-Tat']} (noisy)")

    # --- 4. Cooperation-rate heatmaps ---
    plot_cooperation_heatmap(
        clean_results, strategy_names,
        os.path.join(OUTPUT_DIR, "cooperation_heatmap_no_noise.png"),
        "Cooperation Rate by Strategy Pairing (No Noise)",
    )
    plot_cooperation_heatmap(
        noisy_results, strategy_names,
        os.path.join(OUTPUT_DIR, "cooperation_heatmap_noisy.png"),
        f"Cooperation Rate by Strategy Pairing ({args.noise:.0%} Noise)",
    )
    print("\nSaved cooperation heatmaps to outputs/")

    # --- 5. Evolutionary simulation ---
    print(f"\nRunning evolutionary simulation: {args.generations} generations, noise={args.noise:.0%}")
    history_df = run_evolutionary_simulation(
        ALL_STRATEGIES, generations=args.generations, rounds=args.rounds, noise=args.noise, trials=args.trials
    )
    history_df.to_csv(os.path.join(OUTPUT_DIR, "evolution_history.csv"))
    plot_population_share(
        history_df,
        os.path.join(OUTPUT_DIR, "evolution_population_share.png"),
        f"Strategy Population Share Over {args.generations} Generations ({args.noise:.0%} Noise)",
    )

    final_shares = history_df.iloc[-1].sort_values(ascending=False)
    print("\nFinal population shares")
    print("-" * 24)
    for name, share in final_shares.items():
        print(f"{name:<28} {share:.1%}")

    # --- Write a text summary for the README / portfolio writeup ---
    summary_path = os.path.join(OUTPUT_DIR, "summary.txt")
    with open(summary_path, "w") as f:
        f.write("Iterated Prisoner's Dilemma Tournament - Summary\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Rounds per match: {args.rounds}\n")
        f.write(f"Noise level: {args.noise:.0%}\n")
        f.write(f"Evolutionary generations: {args.generations}\n\n")
        f.write("Ranking - No Noise\n")
        for place, row in enumerate(clean_df.itertuples(), start=1):
            f.write(f"  {place}. {row.strategy} ({row.total_score:.1f})\n")
        f.write("\nRanking - Noisy\n")
        for place, row in enumerate(noisy_df.itertuples(), start=1):
            f.write(f"  {place}. {row.strategy} ({row.total_score:.1f})\n")
        f.write("\nFinal Evolutionary Population Shares\n")
        for name, share in final_shares.items():
            f.write(f"  {name}: {share:.1%}\n")

    print(f"\nAll outputs written to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
