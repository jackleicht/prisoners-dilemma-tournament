"""Match and round-robin tournament engine for the Iterated Prisoner's Dilemma.

Uses the standard Axelrod-style payoff matrix (points, higher is better)
instead of the "years in prison" framing (lower is better) from the
original script, since that's the convention the strategy literature and
this tournament format are built around:

              Opponent Cooperates   Opponent Defects
You Cooperate      3, 3                  0, 5
You Defect         5, 0                  1, 1

T (temptation, 5) > R (reward, 3) > P (punishment, 1) > S (sucker, 0),
and 2R > T + S, which is what makes this a genuine Prisoner's Dilemma.
"""

import random

from strategies import COOPERATE, DEFECT

PAYOFFS = {
    (COOPERATE, COOPERATE): (3, 3),
    (COOPERATE, DEFECT): (0, 5),
    (DEFECT, COOPERATE): (5, 0),
    (DEFECT, DEFECT): (1, 1),
}


def _apply_noise(intended_move, noise):
    """With probability `noise`, flip the intended move (a "trembling hand")."""
    if noise > 0 and random.random() < noise:
        return _flip(intended_move)
    return intended_move


def _flip(move):
    return DEFECT if move == COOPERATE else COOPERATE


def play_match(strategy_a_cls, strategy_b_cls, rounds=200, noise=0.0):
    """Play one match between fresh instances of two strategy classes.

    Strategies decide their move from the *actual* history (post-noise), not
    their own intentions, since that's the only thing they can actually
    observe about what happened. Returns (score_a, score_b, history_a,
    history_b).
    """
    strategy_a = strategy_a_cls()
    strategy_b = strategy_b_cls()
    history_a, history_b = [], []
    score_a = score_b = 0

    for _ in range(rounds):
        intended_a = strategy_a.move(history_a, history_b)
        intended_b = strategy_b.move(history_b, history_a)

        actual_a = _apply_noise(intended_a, noise)
        actual_b = _apply_noise(intended_b, noise)

        payoff_a, payoff_b = PAYOFFS[(actual_a, actual_b)]
        score_a += payoff_a
        score_b += payoff_b

        history_a.append(actual_a)
        history_b.append(actual_b)

    return score_a, score_b, history_a, history_b


def run_round_robin(strategy_classes, rounds=200, noise=0.0):
    """Play every strategy against every other strategy, including itself.

    Returns:
        match_results: dict keyed by (name_a, name_b) -> {
            "score_a", "score_b", "coop_rate_a", "coop_rate_b"
        }
        total_scores: dict of strategy name -> total points across all its matches
    """
    match_results = {}
    total_scores = {cls.name: 0 for cls in strategy_classes}

    for strategy_a_cls in strategy_classes:
        for strategy_b_cls in strategy_classes:
            score_a, score_b, history_a, history_b = play_match(
                strategy_a_cls, strategy_b_cls, rounds=rounds, noise=noise
            )
            coop_rate_a = history_a.count(COOPERATE) / rounds
            coop_rate_b = history_b.count(COOPERATE) / rounds

            match_results[(strategy_a_cls.name, strategy_b_cls.name)] = {
                "score_a": score_a,
                "score_b": score_b,
                "coop_rate_a": coop_rate_a,
                "coop_rate_b": coop_rate_b,
            }
            total_scores[strategy_a_cls.name] += score_a

    return match_results, total_scores


def ranking(total_scores):
    """Return [(name, score), ...] sorted best-to-worst."""
    return sorted(total_scores.items(), key=lambda item: item[1], reverse=True)
