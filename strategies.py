"""Strategy library for the Iterated Prisoner's Dilemma tournament.

Each strategy is a small class with one job: look at the match history so
far and return its next move, "C" (cooperate) or "D" (defect). A fresh
instance is created for every match (see engine.play_match), so strategies
that need memory (Grudger, Pavlov, ...) can safely store state on `self`
without that state leaking into their next match against someone else.

To add a new strategy: subclass Strategy, set `name`, and implement
`move(my_history, opponent_history)`. Both histories are lists of "C"/"D"
strings representing what was *actually played* each round (after noise
has already been applied), oldest move first.
"""

import random

COOPERATE = "C"
DEFECT = "D"


def _flip(move):
    return DEFECT if move == COOPERATE else COOPERATE


class Strategy:
    """Base class. Subclasses must set `name` and implement `move`."""

    name = "Unnamed Strategy"

    def move(self, my_history, opponent_history):
        raise NotImplementedError

    def __str__(self):
        return self.name


class AlwaysCooperate(Strategy):
    name = "Always Cooperate"

    def move(self, my_history, opponent_history):
        return COOPERATE


class AlwaysDefect(Strategy):
    name = "Always Defect"

    def move(self, my_history, opponent_history):
        return DEFECT


class Random(Strategy):
    name = "Random"

    def move(self, my_history, opponent_history):
        return random.choice([COOPERATE, DEFECT])


class TitForTat(Strategy):
    """Cooperate first, then copy whatever the opponent did last round."""

    name = "Tit-for-Tat"

    def move(self, my_history, opponent_history):
        if not opponent_history:
            return COOPERATE
        return opponent_history[-1]


class GenerousTitForTat(Strategy):
    """Tit-for-Tat, but occasionally forgives a defection and cooperates anyway.

    The forgiveness chance keeps a single accidental defection (e.g. from
    noise) from spiraling into permanent mutual retaliation.
    """

    name = "Generous Tit-for-Tat"
    forgiveness_probability = 0.1

    def move(self, my_history, opponent_history):
        if not opponent_history:
            return COOPERATE
        if opponent_history[-1] == DEFECT and random.random() < self.forgiveness_probability:
            return COOPERATE
        return opponent_history[-1]


class Grudger(Strategy):
    """Cooperate until the opponent defects once, then defect forever after."""

    name = "Grudger"

    def __init__(self):
        self.opponent_has_defected = False

    def move(self, my_history, opponent_history):
        if self.opponent_has_defected:
            return DEFECT
        if opponent_history and opponent_history[-1] == DEFECT:
            self.opponent_has_defected = True
            return DEFECT
        return COOPERATE


class Pavlov(Strategy):
    """Win-Stay-Lose-Shift: repeat the last move if it "won", else switch.

    A move "won" whenever the opponent's last move was cooperation, since
    that is exactly the pair of outcomes (mutual cooperation or successful
    exploitation) that scores at or above the reward payoff. Any time the
    opponent defected last, this round's outcome was a loss, so Pavlov
    switches its own move.
    """

    name = "Pavlov (Win-Stay-Lose-Shift)"

    def move(self, my_history, opponent_history):
        if not my_history:
            return COOPERATE
        last_self, last_opponent = my_history[-1], opponent_history[-1]
        won_last_round = last_opponent == COOPERATE
        return last_self if won_last_round else _flip(last_self)


class TitForTwoTats(Strategy):
    """More forgiving than Tit-for-Tat: only defects after two defections in a row."""

    name = "Tit-for-Two-Tats"

    def move(self, my_history, opponent_history):
        if len(opponent_history) < 2:
            return COOPERATE
        if opponent_history[-1] == DEFECT and opponent_history[-2] == DEFECT:
            return DEFECT
        return COOPERATE


ALL_STRATEGIES = [
    AlwaysCooperate,
    AlwaysDefect,
    Random,
    TitForTat,
    GenerousTitForTat,
    Grudger,
    Pavlov,
    TitForTwoTats,
]
