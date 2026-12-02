import random
import time


class TicTacToe:
    def __init__(self, size=3, win_length=3):
        self.size = size
        self.win_length = win_length
        self.board = [[" " for _ in range(size)] for _ in range(size)]

    def display(self):
        for row in self.board:
            print("|".join(row))
            print("-" * (2*self.size - 1))

    def get_valid_moves(self):
        moves = []
        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == " ":
                    moves.append((i, j))
        return moves

    def make_move(self, row, col, player):
        if self.board[row][col] == " ":
            self.board[row][col] = player
            return True
        return False

    def check_winner(self):
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

        for i in range(self.size):
            for j in range(self.size):
                if self.board[i][j] == " ":
                    continue
                player = self.board[i][j]

                for di, dj in directions:
                    count = 0
                    for k in range(self.win_length):
                        ni, nj = i + di * k, j + dj * k
                        if 0 <= ni < self.size and 0 <= nj < self.size and self.board[ni][nj] == player:
                            count += 1
                        else:
                            break
                    if count == self.win_length:
                        return player

        # Check draw
        if all(self.board[i][j] != " " for i in range(self.size) for j in range(self.size)):
            return "Draw"

        return None


# ==============================================================
# STUDENT AGENT
# ==============================================================
class TimeUp(Exception):
    pass


def student_agent(board, player, *, win_length=None):
    size = len(board)
    opponent = "O" if player == "X" else "X"

    # 3 in a row on 3x3, 4 in a row on bigger boards
    if win_length is None:
        win_length = 3 if size == 3 else 4

    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    center = (size - 1) / 2
    time_limit = 1.0  # seconds per move
    deadline = time.perf_counter() + time_limit

    def valid_moves():
        moves = [(i, j) for i in range(size) for j in range(size) if board[i][j] == " "]

        # on big boards only look at cells close to existing pieces
        if size > 4:
            used = [(i, j) for i in range(size) for j in range(size) if board[i][j] != " "]
            near = [m for m in moves
                    if any(max(abs(m[0] - a), abs(m[1] - b)) <= 2 for a, b in used)]
            if near:
                moves = near

        # central cells first, helps the pruning
        moves.sort(key=lambda m: abs(m[0] - center) + abs(m[1] - center))
        return moves

    # does the piece just placed at (r, c) make a line?
    def wins_at(r, c, p):
        for di, dj in directions:
            count = 1
            for sign in (1, -1):
                ni, nj = r + sign * di, c + sign * dj
                while 0 <= ni < size and 0 <= nj < size and board[ni][nj] == p:
                    count += 1
                    ni += sign * di
                    nj += sign * dj
            if count >= win_length:
                return True
        return False

    def evaluate():
        score = 0
        for i in range(size):
            for j in range(size):
                for di, dj in directions:
                    cells = []
                    for k in range(win_length):
                        r, c = i + k * di, j + k * dj
                        if not (0 <= r < size and 0 <= c < size):
                            break
                        cells.append(board[r][c])
                    if len(cells) != win_length:
                        continue

                    mine = cells.count(player)
                    theirs = cells.count(opponent)
                    if mine > 0 and theirs > 0:
                        continue  # blocked line

                    if mine > 0:
                        score += 10 ** mine
                    elif theirs > 0:
                        score -= 1.2 * 10 ** theirs  # opponent counts a bit more
        return score

    def minimax(depth, maximizing, alpha, beta):
        if time.perf_counter() > deadline:
            raise TimeUp

        moves = valid_moves()
        if not moves:
            return 0
        if depth == 0:
            return evaluate()

        current = player if maximizing else opponent
        best = -float("inf") if maximizing else float("inf")

        for r, c in moves:
            board[r][c] = current
            try:
                if wins_at(r, c, current):
                    value = 1000000 + depth if maximizing else -1000000 - depth
                else:
                    value = minimax(depth - 1, not maximizing, alpha, beta)
            finally:
                board[r][c] = " "  # always undo the move, even if time is up

            if maximizing:
                best = max(best, value)
                alpha = max(alpha, best)
            else:
                best = min(best, value)
                beta = min(beta, best)
            if beta <= alpha:
                break
        return best

    moves = valid_moves()
    if not moves:
        return None

    # first move: take the center
    if len(moves) == size * size:
        return (size // 2, size // 2)

    # win now if possible
    for r, c in moves:
        board[r][c] = player
        wins = wins_at(r, c, player)
        board[r][c] = " "
        if wins:
            return (r, c)

    # block the opponent if he can win next turn
    for r, c in moves:
        board[r][c] = opponent
        wins = wins_at(r, c, opponent)
        board[r][c] = " "
        if wins:
            return (r, c)

    # iterative deepening: search deeper and deeper until time runs out
    best_move = moves[0]
    for depth in range(1, len(moves) + 1):
        try:
            best_score = -float("inf")
            current_best = None
            # try the best move of the previous depth first
            order = [best_move] + [m for m in moves if m != best_move]
            for r, c in order:
                board[r][c] = player
                try:
                    if wins_at(r, c, player):
                        score = 1000000 + depth
                    else:
                        score = minimax(depth - 1, False, best_score, float("inf"))
                finally:
                    board[r][c] = " "
                if score > best_score:
                    best_score = score
                    current_best = (r, c)
        except TimeUp:
            break  # keep the move from the last finished depth

        best_move = current_best
        if abs(best_score) >= 1000000:
            break  # forced win or loss, no need to go deeper

    return best_move


# ==============================================================
# Do not Touch (Tournament runner example)
# ==============================================================
def play_game(agent_x, agent_o, size=5, win_length=3, display=False):
    game = TicTacToe(size=size, win_length=win_length)
    current_player = "X"
    agents = {"X": agent_x, "O": agent_o}

    while True:
        move = agents[current_player](game.board, current_player)
        game.make_move(*move, current_player)
        if display:
            game.display()
            print()
        result = game.check_winner()
        if result:
            return result
        current_player = "O" if current_player == "X" else "X"


if __name__ == "__main__":
    # Student agent vs random agent
    def random_agent(board, player):
        moves = [(i, j) for i in range(len(board)) for j in range(len(board)) if board[i][j] == " "]
        return random.choice(moves)

    result = play_game(student_agent, random_agent, size=5, win_length=4, display=True)
    print("Result:", result)
