"""Seeded check of all rule pairs from the attached test.py."""
import argparse
import csv
import random
from collections import Counter
from functools import partial
from pathlib import Path

from tic_tac_toe import play_game, student_agent

RULES = [(3, 3), (4, 4), (5, 4), (5, 3)]


def evaluate(games):
    rows = []
    for size, win_length in RULES:
        agent = partial(student_agent, win_length=win_length)
        outcomes = Counter()
        for game in range(games):
            rng = random.Random(game)

            def random_agent(board, player):
                available = [(r, c) for r, row in enumerate(board)
                             for c, value in enumerate(row) if value == ' ']
                return rng.choice(available)

            mark = 'X' if game % 2 == 0 else 'O'
            players = (agent, random_agent) if mark == 'X' else (random_agent, agent)
            result = play_game(*players, size=size, win_length=win_length)
            outcome = 'win' if result == mark else 'draw' if result == 'Draw' else 'loss'
            outcomes[outcome] += 1
            rows.append((size, win_length, game, mark, result, outcome))
        print(f'{size}x{size}, k={win_length}: {dict(outcomes)}', flush=True)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--games', type=int, default=20, help='Games per rule pair')
    parser.add_argument('--csv', type=Path, help='Optional per-game output path')
    args = parser.parse_args()
    if args.games < 2 or args.games % 2:
        parser.error('--games must be a positive even number of at least two')
    results = evaluate(args.games)
    if args.csv:
        with args.csv.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['size', 'win_length', 'seed', 'agent_mark', 'result', 'outcome'])
            writer.writerows(results)
