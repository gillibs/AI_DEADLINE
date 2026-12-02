import csv
import random
from pathlib import Path

from tic_tac_toe import play_game, student_agent


def main():
    rows = []
    for size, win_length, games_per_role in [(3, 3, 20), (5, 4, 10)]:
        for mark in ("X", "O"):
            wins = draws = losses = 0
            for seed in range(games_per_role):
                rng = random.Random(seed)

                def random_agent(board, player):
                    return rng.choice([
                        (row, column)
                        for row, values in enumerate(board)
                        for column, value in enumerate(values)
                        if value == " "
                    ])

                agents = (student_agent, random_agent) if mark == "X" else (random_agent, student_agent)
                result = play_game(*agents, size=size, win_length=win_length)
                wins += result == mark
                draws += result == "Draw"
                losses += result not in (mark, "Draw")
            rows.append((size, win_length, mark, wins, draws, losses, 3 * wins + draws))
            print(rows[-1], flush=True)

    with Path(__file__).with_name("results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["board_size", "win_length", "student_mark", "wins", "draws", "losses", "points"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
