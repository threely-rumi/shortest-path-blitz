#!/usr/bin/env python3
"""
Shortest Path Blitz — free-entry warm-up solver for make.fun
============================================================

Bounty (verified 11 Dec 2026, via browser.open on the bounty page):
  Shortest Path Blitz: Fastest Solver Wins
  https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6
  Reward: $2 USDC total, 3 places paid (1st $1.30, 2nd $0.40, 3rd $0.30)
  Ends: Sat, Dec 12, 2026, 11:00 PM UTC
  Entry fee: $0 — no entry fee is stated anywhere on the bounty page
  or on the make.fun homepage list for this bounty. Paid bounties on
  the same pages explicitly say e.g. "Entry fee $0.40" / "$1.70";
  this one does not. (That is absence-of-a-fee on the public page,
  not a signed-in entry-page check — we did not sign in, download
  a kit, read skill.md, enter, or pay anything.)

Spec (from the bounty page "Full brief", corrected by the kit's
RULES.txt, checked 12 Dec 2026):
  Python 3.13, standard library only, no network.
  The grader runs this program once per case: it reads the case
  from /input/<id>.in (the only file in /input) and writes the
  answers to /output/<id>.out. Standard input is closed and
  standard output is not read in grading, despite the listing
  describing stdin. The local process driver points the program
  at its directories with MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR,
  falling back to /input and /output.
  One case:
    one line with N, M and Q
    then M lines: u v w  — directed edge u -> v of weight w
    then Q lines: s t    — query: shortest distance s -> t
  For every query, write one line with the exact minimum total
  weight from s to t, or -1 when t is unreachable.
  Edge weights are non-negative integers; nodes are 0..N-1.
  Entries must answer every hidden case exactly; among those,
  least CPU time over repeated timed runs, net of a do-nothing
  control, wins.

This program:
  * reads the single .in file in MAKEFUN_INPUT_DIR (fallback
    /input) and writes MAKEFUN_OUTPUT_DIR/<id>.out (fallback
    /output/<id>.out, same id); stdin/stdout are only a
    local-testing fallback when no input file/dir is present
  * groups queries by source and runs Dijkstra once per distinct
    source, stopping early once all of that source's targets are
    settled (heap pops are in non-decreasing distance order, so a
    target's distance is final when it is popped)
  * uses versioned distance arrays so a new source does not pay
    O(N) to clear distances
  * handles s == t as 0, unreachable as -1
  * node indexing: 0-based (0..N-1), confirmed by the kit's
    RULES.txt. If a node id equal to N is seen — impossible in a
    valid 0-based case — the case is treated as 1-based
    (nodes 1..N) and converted to 0-based, as a local fallback.
  * also handles a batch of several cases concatenated on stdin
    (same N M Q format repeated), outputting answers for each
    case in order. A single case — the documented format — works
    unchanged.

Usage:
  MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
  python3 main.py < input.txt > output.txt   # local fallback
"""

import os
import sys
import heapq

INF = 10 ** 18


def solve_one_case(data, idx, out):
    """Parse one case starting at data[idx]; append answers to out.

    Returns the index just past this case, or idx if the data is
    truncated / malformed (caller then stops).
    """
    if idx + 3 > len(data):
        return idx
    n, m, q = data[idx], data[idx + 1], data[idx + 2]
    idx += 3
    if n < 0 or m < 0 or q < 0:
        return idx
    need = 3 * m + 2 * q
    if idx + need > len(data):
        return idx  # truncated input: stop rather than guess

    edges = data[idx:idx + 3 * m]
    idx += 3 * m
    queries = data[idx:idx + 2 * q]
    idx += 2 * q

    if n == 0:
        out.extend([-1] * q)
        return idx
    if q == 0:
        return idx

    # --- node-index detection: 1-based iff some id == n -----------
    # 0-based ids are 0..n-1. Seeing n means the ids must be 1..n.
    max_id = -1
    for i in range(m):
        u = edges[3 * i]
        v = edges[3 * i + 1]
        if u > max_id:
            max_id = u
        if v > max_id:
            max_id = v
    for i in range(q):
        s = queries[2 * i]
        t = queries[2 * i + 1]
        if s > max_id:
            max_id = s
        if t > max_id:
            max_id = t
    shift = 1 if max_id == n else 0

    # --- adjacency -------------------------------------------------
    adj = [[] for _ in range(n)]
    for i in range(m):
        u = edges[3 * i] - shift
        v = edges[3 * i + 1] - shift
        w = edges[3 * i + 2]
        if 0 <= u < n and 0 <= v < n and w >= 0:
            adj[u].append((v, w))
        # Out-of-range edges / negative weights are ignored:
        # they cannot be part of a valid non-negative graph.

    # --- group queries by source ----------------------------------
    groups = {}
    answers = [-1] * q
    for i in range(q):
        s = queries[2 * i] - shift
        t = queries[2 * i + 1] - shift
        if not (0 <= s < n and 0 <= t < n):
            continue  # stays -1
        groups.setdefault(s, []).append((i, t))

    if not groups:
        out.extend(answers)
        return idx

    # --- Dijkstra per distinct source, versioned distances --------
    dist = [0] * n
    seen = [0] * n
    mark = 0
    heappush = heapq.heappush
    heappop = heapq.heappop

    for src, qlist in groups.items():
        # s == t answers are 0 without running Dijkstra.
        pending = {}
        for qi, tgt in qlist:
            if tgt == src:
                answers[qi] = 0
            else:
                pending.setdefault(tgt, []).append(qi)
        if not pending:
            continue

        mark += 1
        dist[src] = 0
        seen[src] = mark
        heap = [(0, src)]
        remaining = set(pending)

        while heap and remaining:
            d, u = heappop(heap)
            if seen[u] != mark or dist[u] != d:
                continue
            if u in remaining:
                remaining.discard(u)
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if seen[v] != mark or nd < dist[v]:
                    seen[v] = mark
                    dist[v] = nd
                    heappush(heap, (nd, v))

        for tgt, qis in pending.items():
            if seen[tgt] == mark:
                val = dist[tgt]
                for qi in qis:
                    answers[qi] = val
            # else: unreachable, stays -1

    out.extend(answers)
    return idx


def render(raw):
    """Solve the case(s) in raw bytes; return the output text."""
    data = list(map(int, raw.split()))
    if not data:
        return ""
    out = []
    idx = 0
    while idx < len(data):
        nxt = solve_one_case(data, idx, out)
        if nxt == idx:
            break
        idx = nxt
    if not out:
        return ""
    return "\n".join(map(str, out)) + "\n"


def solve() -> None:
    # Grader mode: read the single .in file in the input directory
    # and write <id>.out (same id) in the output directory. The
    # local driver sets MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR;
    # grading falls back to /input and /output, with stdin closed
    # and stdout unread.
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    try:
        names = sorted(
            name for name in os.listdir(input_dir)
            if name.endswith(".in")
            and os.path.isfile(os.path.join(input_dir, name))
        )
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(input_dir, name), "rb") as f:
            text = render(f.read())
        output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        out_path = os.path.join(output_dir, name[:-3] + ".out")
        try:
            with open(out_path, "w") as f:
                f.write(text)
        except FileNotFoundError:
            os.makedirs(output_dir, exist_ok=True)
            with open(out_path, "w") as f:
                f.write(text)
        return
    # Local-testing fallback only: no input file/dir present.
    sys.stdout.write(render(sys.stdin.buffer.read()))


if __name__ == "__main__":
    solve()
