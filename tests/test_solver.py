import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.py"


def run_solver(inp: str) -> str:
    r = subprocess.run(
        [sys.executable, str(MAIN)],
        input=inp.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
    )
    assert r.returncode == 0, f"exit {r.returncode}: {r.stderr.decode()}"
    return r.stdout.decode()


def ref_dijkstra(n, edges, s):
    """Naive O(N^2) Dijkstra, independent reference for tests."""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    inf = 10**18
    dist = [inf] * n
    done = [False] * n
    dist[s] = 0
    for _ in range(n):
        u = -1
        best = inf
        for i in range(n):
            if not done[i] and dist[i] < best:
                best = dist[i]
                u = i
        if u == -1:
            break
        done[u] = True
        for v, w in adj[u]:
            if dist[v] > dist[u] + w:
                dist[v] = dist[u] + w
    return dist


class TestSolver(unittest.TestCase):
    def test_basic_triangle(self):
        # 0->1 (1), 1->2 (2), 0->2 (10): shortest 0->2 is 3
        inp = "3 3 3\n0 1 1\n1 2 2\n0 2 10\n0 2\n0 1\n2 0\n"
        self.assertEqual(run_solver(inp), "3\n1\n-1\n")

    def test_self_and_unreachable(self):
        inp = "2 1 3\n0 1 5\n0 0\n1 1\n1 0\n"
        self.assertEqual(run_solver(inp), "0\n0\n-1\n")

    def test_zero_weight_and_parallel_edges(self):
        # parallel edges 0->1 weight 7 and 2; zero-weight edge 1->2
        inp = "3 3 1\n0 1 7\n0 1 2\n1 2 0\n0 2\n"
        self.assertEqual(run_solver(inp), "2\n")

    def test_one_based_detection(self):
        # nodes 1..3, node id 3 == N, so treated as 1-based
        inp = "3 2 1\n1 2 4\n2 3 5\n1 3\n"
        self.assertEqual(run_solver(inp), "9\n")

    def test_grouped_sources(self):
        # several queries sharing sources; also duplicate queries
        inp = (
            "4 4 5\n"
            "0 1 1\n0 2 4\n1 3 1\n2 3 1\n"
            "0 3\n0 3\n0 1\n2 3\n3 0\n"
        )
        self.assertEqual(run_solver(inp), "2\n2\n1\n1\n-1\n")

    def test_empty_input(self):
        self.assertEqual(run_solver(""), "")

    def test_no_edges(self):
        inp = "3 0 2\n0 2\n1 1\n"
        self.assertEqual(run_solver(inp), "-1\n0\n")

    def test_two_cases_concatenated(self):
        # batch mode: two cases back to back
        inp = "2 1 1\n0 1 3\n0 1\n2 1 1\n0 1 7\n1 0\n"
        self.assertEqual(run_solver(inp), "3\n-1\n")

    def test_random_vs_reference(self):
        rng = random.Random(12345)
        for trial in range(30):
            n = rng.randint(1, 12)
            m = rng.randint(0, 30)
            edges = []
            for _ in range(m):
                u = rng.randrange(n)
                v = rng.randrange(n)
                w = rng.randint(0, 9)
                edges.append((u, v, w))
            q = rng.randint(1, 8)
            queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
            lines = [f"{n} {m} {q}"]
            lines += [f"{u} {v} {w}" for u, v, w in edges]
            lines += [f"{s} {t}" for s, t in queries]
            inp = "\n".join(lines) + "\n"
            got = [int(x) for x in run_solver(inp).split()]
            expected = []
            cache = {}
            for s, t in queries:
                if s not in cache:
                    cache[s] = ref_dijkstra(n, edges, s)
                d = cache[s][t]
                expected.append(-1 if d >= 10**18 else d)
            self.assertEqual(got, expected, f"trial {trial}\n{inp}")


if __name__ == "__main__":
    unittest.main()
