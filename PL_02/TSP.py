import math
import random
import matplotlib.pyplot as plt

class TSPEnvironment:
    def __init__(self, cities):
        self.cities = cities  # list of (x, y) coordinates
        self.n = len(cities)
        self.dist_matrix = self._compute_distances()

    def _compute_distances(self):
        n = self.n
        dist = [[0]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    xi, yi = self.cities[i]
                    xj, yj = self.cities[j]
                    dist[i][j] = math.hypot(xi - xj, yi - yj)
        return dist

    def evaluate(self, tour):
        """Compute total distance of a tour (must visit all cities and return)."""
        total = 0
        for i in range(len(tour)):
            j = (i + 1) % len(tour)
            total += self.dist_matrix[tour[i]][tour[j]]
        return total

    def plot(self, tour=None):
        xs, ys = zip(*self.cities)
        plt.scatter(xs, ys, c="blue")

        for i, (x, y) in enumerate(self.cities):
            plt.text(x+1, y+1, str(i), fontsize=9)

        if tour:
            for i in range(len(tour)):
                j = (i + 1) % len(tour)
                x1, y1 = self.cities[tour[i]]
                x2, y2 = self.cities[tour[j]]
                plt.plot([x1, x2], [y1, y2], 'r-')
        plt.show()


# ==============================================================
# ADAPT THIS FUNCTION
# ==============================================================
def student_solver(env):
    # Random-restart hill climbing with 2-opt
    D = env.dist_matrix
    n = env.n
    random.seed(0)  # reproducible result
    best = None

    for attempt in range(200):
        # Random starting tour
        tour = list(range(n))
        random.shuffle(tour)

        # 2-opt: reverse a segment if it makes the tour shorter
        improved = True
        while improved:
            improved = False
            for i in range(n - 1):
                for j in range(i + 2, n):
                    a, b = tour[i], tour[i + 1]
                    c, d = tour[j], tour[(j + 1) % n]
                    if D[a][c] + D[b][d] < D[a][b] + D[c][d] - 1e-9:
                        tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])
                        improved = True

        # Keep the shortest tour found
        if best is None or env.evaluate(tour) < env.evaluate(best):
            best = tour

    return best


# ==============================================================
# Do not Touch;
# ==============================================================

if __name__ == "__main__":
    MODE = "fixed"

    if MODE == "fixed":
        # Static cities so that you can compare with other groups
        cities = [
            (10, 10), (20, 30), (40, 20), (50, 50), (30, 70),
            (60, 80), (90, 40), (70, 10), (80, 60), (20, 80),
            (15, 55), (25, 15), (35, 90), (45, 40), (55, 65),
            (65, 25), (75, 75), (85, 20), (95, 55), (50, 10),
            (10, 90), (30, 50), (60, 30), (80, 90), (100, 50)
        ]
    else:
        # Random instance (different each run)
        cities = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(25)]

    env = TSPEnvironment(cities)

    # Run student solver
    tour = student_solver(env)
    distance = env.evaluate(tour)

    print("Tour:", tour)
    print("Distance:", distance)

    # Plot solution
    env.plot(tour)
