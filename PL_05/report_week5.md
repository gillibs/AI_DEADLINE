# Tic-Tac-Toe

## Problem and implementation

The agent selects legal moves as X or O. It takes the centre on an empty board, checks immediate wins, then blocks immediate threats. Otherwise it uses minimax with alpha-beta pruning and iterative deepening. The heuristic rewards unblocked lines and weights opponent threats by 1.2. Move ordering favours central cells. On boards larger than four, a neighbourhood filter restricts candidate moves when nearby cells exist. Search keeps the last completed depth within an approximately one-second move budget.

![Figure 1. Original source, seeded random opponents: 20 games per role on 3x3/k=3 and 10 per role on 5x5/k=4.](pl05_outcomes.png)
Figure 1. Original source, seeded random opponents: 20 games per role on 3x3/k=3 and 10 per role on 5x5/k=4.

The 60-game audit reproduced 56 wins, four draws and zero losses. All four draws occurred as O on 3x3. Every returned move was legal, and the board remained unchanged after each call. Twenty additional games against an exact, memoised 3x3 minimax opponent (ten tie-breaking seeds per role) all ended in draws. This supports correct play in these tested games, without proving every reachable state or larger-board strategy.

## Limitations and correction

The attached local test imports a missing module and includes 5x5/k=3, although the original agent assumed k=4 on 5x5. The local correction adds an optional win-length parameter and a monotonic timer. The runnable adaptation explicitly binds the same rule for agent and runner. Seven regression checks passed, including a tactical 5x5/k=3 case.

A new run used 20 seeded games per attached rule pair with alternating roles. Wins/draws/losses: 3x3/k=3: 17/3/0, 4x4/k=4: 16/4/0, 5x5/k=4: 20/0/0, 5x5/k=3: 20/0/0. These are separate from the original 60-game benchmark. The attachment supplies a local test. The complete tournament statement remains unavailable.

Maximum measured original-agent call: 1.0014 seconds. Timer checks run inside search. Candidate filtering, evaluation cutoffs and immediate-block tie choices can miss better strategies on larger boards. Stronger tactical opponents and broader state coverage would extend the evaluation.

## Reproduction

Run these commands from the repository root with Python 3.10+.

```text
python PL_05/benchmark.py
python PL_05/benchmark_attached_cases.py --csv PL_05/results_attached_cases.csv
```

[Original benchmark summary](results.csv), [attached test cases](results_attached_cases.csv), and [3x3 games against an exact opponent](results_exact_opponent.csv). The time budget makes larger-board results dependent on machine speed.
