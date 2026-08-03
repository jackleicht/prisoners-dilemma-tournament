# Iterated Prisoner's Dilemma Tournament

A from-scratch simulation of the iterated Prisoner's Dilemma, modeled on
[Robert Axelrod's 1984 tournament](https://en.wikipedia.org/wiki/The_Evolution_of_Cooperation).
Eight classic strategies compete in a round-robin tournament under both
perfect and noisy conditions, and then compete again in a population-based
evolutionary simulation to see which ones actually survive over time.

## What it does

1. **Strategy library** (`strategies.py`) — 8 self-contained strategies:
   Always Cooperate, Always Defect, Random, Tit-for-Tat, Generous
   Tit-for-Tat, Grudger, Pavlov (Win-Stay-Lose-Shift), and
   Tit-for-Two-Tats.
2. **Round-robin tournament** (`engine.py`) — every strategy plays every
   other strategy (and itself) over 200 rounds using the standard
   Axelrod payoff matrix, producing a full score matrix.
3. **Noise** — each intended move has a configurable chance (default 5%)
   of flipping before it's played, simulating miscommunication or
   mistakes. The tournament is run once under perfect conditions and
   once under noise so you can see how rankings shift.
4. **Cooperation-rate heatmap** (`visualize.py`) — a heatmap of how often
   each strategy cooperates against each opponent.
5. **Evolutionary simulation** (`evolution.py`) — starting from an equal
   population share for all 8 strategies, population share is reallocated
   each generation toward strategies that outscore the population average
   (replicator dynamics), over 100 generations.

Running `main.py` executes all of the above and writes every result
(CSVs, PNGs, a text summary) to `outputs/`.

## Key findings

With the default settings (`--rounds 200 --noise 0.05 --generations 100 --seed 42`):

**Under perfect conditions, strict Tit-for-Tat is a top performer:**

| Rank | Strategy | Score |
|---|---|---|
| 1 | Grudger | 4394 |
| 2 | Tit-for-Tat | 4272 |
| 3 | Generous Tit-for-Tat | 4193 |
| 4 | Tit-for-Two-Tats | 4178 |
| 5 | Pavlov | 4131 |

**Introduce 5% noise, and Generous Tit-for-Tat takes over the top spot:**

| Rank | Strategy | Score |
|---|---|---|
| 1 | Generous Tit-for-Tat | 3585 |
| 2 | Pavlov | 3568 |
| 3 | Tit-for-Tat | 3560 |
| 4 | Grudger | 3518 |
| 5 | Always Defect | 3497 |

This is the classic result from Axelrod's later noisy-tournament work:
strict Tit-for-Tat and Grudger can't tell an accidental defection from a
real betrayal, so a single mistake locks two Tit-for-Tat players (or a
Grudger and anyone else) into a costly cycle of retaliation. Generous
Tit-for-Tat's willingness to occasionally forgive a defection prevents
that spiral, which is worth more than the exploitation it occasionally
suffers.

**The evolutionary simulation confirms this isn't a fluke of one
tournament — it's a stable outcome.** Run forward over 100 generations,
`Always Defect` and `Grudger` both go extinct (0.0% population share),
while the forgiving strategies take over the population:

![Population share over generations](outputs/evolution_population_share.png)

- Generous Tit-for-Tat: 41.8%
- Tit-for-Two-Tats: 40.3%
- Tit-for-Tat: 12.4%
- Always Cooperate: 4.5%
- Pavlov / Random: <1% each

Interestingly, **Grudger dies out here even though it topped the
noise-free tournament.** A single strategy's score against a fixed set of
opponents isn't the same as its fitness in a population, where small,
repeated disadvantages compound generation over generation. Grudger's one
weakness — it can never forgive, so noise permanently poisons its
relationship with cooperative strategies — is small in a single 200-round
match but fatal over 100 generations of compounding.

**Cooperation rates under noise** show the same story visually — Grudger's
row is almost entirely red (it stops cooperating with almost everyone
after one accidental defection), while Generous Tit-for-Tat and
Tit-for-Two-Tats stay mostly green even against each other:

![Cooperation rate heatmap under noise](outputs/cooperation_heatmap_noisy.png)

## Project structure

```
prisoners_dilemma_tournament/
├── strategies.py   # the 8 strategies (add new ones here)
├── engine.py       # payoff matrix, noise, match + round-robin logic
├── evolution.py    # population-share replicator dynamics simulation
├── visualize.py    # heatmap + population share chart generation
├── main.py         # runs everything end to end
├── requirements.txt
└── outputs/        # generated CSVs and PNGs land here
```

## How to run it

```bash
cd prisoners_dilemma_tournament
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Optional flags:

```bash
python main.py --rounds 300 --noise 0.1 --generations 150 --seed 7
```

| Flag | Default | Meaning |
|---|---|---|
| `--rounds` | 200 | Rounds played per match |
| `--noise` | 0.05 | Chance an intended move accidentally flips |
| `--generations` | 100 | Generations in the evolutionary simulation |
| `--trials` | 10 | Round-robins averaged when building the evolutionary payoff matrix (smooths out randomness from stochastic strategies) |
| `--seed` | 42 | Random seed, for reproducible output. Use `-1` for a fresh random run each time |

## Adding a new strategy

Every strategy is a class in `strategies.py` with a `move(my_history,
opponent_history)` method that returns `"C"` or `"D"`. Add a new class,
give it a `name`, and append it to `ALL_STRATEGIES` at the bottom of the
file — it will automatically be included in the tournament, heatmap, and
evolutionary simulation.

## Background

This project started as a much simpler script for an intro Economics/
Statistics course assignment (fixed cooperate/defect/random strategies
over Monte Carlo trials with a "years in prison" payoff). This version
replaces that with the standard points-based Axelrod payoff matrix, a
full library of 8 named strategies, noise, and a population-level
evolutionary model, to match the structure of real iterated-game-theory
research.
