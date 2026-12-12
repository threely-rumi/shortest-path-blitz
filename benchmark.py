#!/usr/bin/env python3
"""Benchmark the solver on generated sparse graphs.

Generates deterministic random graphs (seeded) and times main.py
end-to-end, including process start and stdin parsing.
"""
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "main.py"


def gen(n, m, q, seed):
    rng = random.Random(seed)
    lines = [f"{n} {m} {q}"]
    for _ in range(m):
        u = rng.randrange(n)
        v = rng.randrange(n)
        w = rng.randint(1, 100)
        lines.append(f"{u} {v} {w}")
    for _ in range(q):
        lines.append(f"{rng.randrange(n)} {rng.randrange(n)}")
    return "\n".join(lines) + "\n"


def bench(name, n, m, q, seed=7):
    inp = gen(n, m, q, seed)
    t0 = time.perf_counter()
    r = subprocess.run(
        [sys.executable, str(MAIN)],
        input=inp.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    dt = time.perf_counter() - t0
    assert r.returncode == 0, r.stderr.decode()
    lines = r.stdout.decode().splitlines()
    assert len(lines) == q, f"{name}: expected {q} lines, got {len(lines)}"
    print(f"{name}: N={n} M={m} Q={q} -> {dt:.3f}s, "
          f"{len(lines)} answers, first 3: {lines[:3]}")
    return dt


if __name__ == "__main__":
    print(f"python: {sys.version.split()[0]}")
    bench("small", 1_000, 5_000, 50)
    bench("medium", 10_000, 50_000, 100)
    bench("large", 20_000, 100_000, 100)
    bench("large-few-sources", 50_000, 200_000, 10)
    bench("many-queries-same-sources", 10_000, 50_000, 500)
