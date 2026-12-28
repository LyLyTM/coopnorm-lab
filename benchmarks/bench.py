"""Benchmark tables for coopnorm-lab.  Run: python3 benchmarks/bench.py"""

import os
import sys
from fractions import Fraction
from itertools import product

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from coopnorm import (  # noqa: E402
    Game, NormBeliefs, block_stable, census_pair_games, core,
    core_and_norm, erode_cap, named_games, norm_stable,
    observation_erosion, regimes, set_stats, shapley,
)

F = Fraction
NORMS = {
    "eq0": ("eq", F(0)),
    "eq1/6": ("eq", F(1, 6)),
    "cap1/2": ("cap", F(1, 2)),
    "cap2/3": ("cap", F(2, 3)),
    "floor1/6": ("floor", F(1, 6)),
    "ratio2": ("ratio", 2),
    "rolecap": ("rolecap", (F(3, 4), F(1, 2), F(1, 2))),
}


def table1_named():
    print("== 1. Named games (T=24, 325 allocations): "
          "|core| |core&norm| |block-stable| |norm-stable| ==")
    for gname, game in named_games(24).items():
        print(f"{gname:10s} core={len(core(game))}")
        for nname, norm in NORMS.items():
            b = NormBeliefs.shared(norm, 3)
            print(f"  {nname:9s} core&norm={len(core_and_norm(game, b)):4d} "
                  f"block={len(block_stable(game, b)):4d} "
                  f"norm-stable={len(norm_stable(game, b)):4d}")


def table2_census():
    print("\n== 2. Census 125 pair-value games: regime counts ==")
    games = census_pair_games()
    for nname, norm in NORMS.items():
        agg = {}
        for game in games:
            r = regimes(game, NormBeliefs.shared(norm, 3))
            for k in ("expands", "rescues_empty_core", "restricts",
                      "disjoint_from_core",
                      "norm_stable_empty_core_nonempty"):
                agg[k] = agg.get(k, 0) + r[k]
        print(f"  {nname:9s} " + " ".join(f"{k}={v}" for k, v in agg.items()))


def table3_cap_sweep():
    print("\n== 3. Cap sweep: |block-stable| / |norm-stable| (core in []) ==")
    games = named_games(24)
    for cap in [F(1, 3), F(5, 12), F(1, 2), F(7, 12), F(2, 3), F(3, 4), F(1)]:
        row = []
        for gname in ("majority", "apex", "pairbonus", "asym", "glove"):
            game = games[gname]
            b = NormBeliefs.shared(("cap", cap), 3)
            row.append(f"{gname} {len(block_stable(game, b))}/"
                       f"{len(norm_stable(game, b))} [{len(core(game))}]")
        print(f"  cap={cap}: " + "  ".join(row))


def table4_eq_sweep():
    print("\n== 4. Equality-tolerance sweep ==")
    games = named_games(24)
    for d in [F(0), F(1, 12), F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(1)]:
        row = []
        for gname in ("apex", "pairbonus", "asym", "glove"):
            game = games[gname]
            b = NormBeliefs.shared(("eq", d), 3)
            row.append(f"{gname} {len(block_stable(game, b))}/"
                       f"{len(norm_stable(game, b))}")
        print(f"  delta={d}: " + "  ".join(row))


def table5_beliefs():
    print("\n== 5. Heterogeneous cap beliefs (each player cap in "
          "{1/2,2/3,1}, unanimous): profile census ==")
    for gname in ("pairbonus", "asym", "apex"):
        game = named_games(24)[gname]
        sizes = []
        for caps in product([F(1, 2), F(2, 3), F(1)], repeat=3):
            b = NormBeliefs([("cap", c) for c in caps])
            sizes.append((len(block_stable(game, b)),
                          len(norm_stable(game, b))))
        from collections import Counter
        print(f"  {gname}: distinct (block,norm-stable) sizes "
              f"{sorted(Counter(sizes).items())}")


def table6_rules():
    print("\n== 6. Aggregation rule, beliefs caps (1/2, 1/2, 1) ==")
    for gname in ("pairbonus", "asym", "apex", "glove"):
        game = named_games(24)[gname]
        row = []
        for rule in ("unanimous", "majority", "any"):
            b = NormBeliefs([("cap", F(1, 2)), ("cap", F(1, 2)),
                             ("cap", F(1))], rule=rule)
            row.append(f"{rule} {len(block_stable(game, b))}/"
                       f"{len(norm_stable(game, b))}")
        print(f"  {gname}: " + "  ".join(row))


def table7_erosion():
    print("\n== 7. Erosion: cap widens 1/3 -> 1 ==")
    caps = [F(1, 3), F(5, 12), F(1, 2), F(7, 12), F(2, 3), F(3, 4),
            F(5, 6), F(1)]
    for gname in ("pairbonus", "asym", "apex"):
        rows = erode_cap(named_games(24)[gname], caps)
        print(f"  {gname}: " + "  ".join(
            f"{c}:{bs}/{ns}" for c, bs, ns, _ in rows)
            + f"  core={rows[0][3]}")
    # observation-driven: repeatedly observe pair split (9,3) of 12
    obs = [((9, 3), [0, 1])] * 6
    traj = observation_erosion(None, "cap", F(1, 2), F(1, 12), obs)
    print(f"  observe (9,3) splits, cap from 1/2 step 1/12: {traj}")
    obs2 = [((6, 6), [0, 1]), ((9, 3), [0, 1]), ((6, 6), [0, 1]),
            ((10, 2), [0, 1]), ((12, 0), [0, 1])]
    traj2 = observation_erosion(None, "cap", F(1, 2), F(1, 12), obs2)
    print(f"  mixed observations: {traj2}")


def table8_n4():
    print("\n== 8. Four players, T=24 (2925 allocations) ==")
    games = {
        "majority4": Game.symmetric(4, 24, {0: 0, 1: 0, 2: 0, 3: 24, 4: 24}),
        "pairbonus4": Game.symmetric(4, 24, {0: 0, 1: 0, 2: 12, 3: 18, 4: 24}),
        "unanimity4": Game.symmetric(4, 24, {0: 0, 1: 0, 2: 0, 3: 0, 4: 24}),
        "threshold4": Game.symmetric(4, 24, {0: 0, 1: 0, 2: 8, 3: 16, 4: 24}),
    }
    for gname, game in games.items():
        print(f"  {gname}: core={len(core(game))}")
        for nname, norm in [("eq0", ("eq", F(0))), ("eq1/6", ("eq", F(1, 6))),
                            ("cap1/2", ("cap", F(1, 2))),
                            ("cap1/3", ("cap", F(1, 3))),
                            ("floor1/8", ("floor", F(1, 8)))]:
            b = NormBeliefs.shared(norm, 4)
            print(f"    {nname:9s} block={len(block_stable(game, b)):5d} "
                  f"norm-stable={len(norm_stable(game, b)):5d} "
                  f"core&norm={len(core_and_norm(game, b)):5d}")


def table9_inequality():
    print("\n== 9. Inequality of stable sets (pairbonus & asym, cap1/2): "
          "size, best worst-share, mean Gini ==")
    for gname in ("pairbonus", "asym", "glove", "apex"):
        game = named_games(24)[gname]
        b = NormBeliefs.shared(("cap", F(1, 2)), 3)
        for label, allocs in [("core", core(game)),
                              ("block", block_stable(game, b)),
                              ("norm-stable", norm_stable(game, b))]:
            size, worst, gini = set_stats(allocs)
            g = f"{float(gini):.4f}" if gini is not None else "-"
            print(f"  {gname:10s} {label:12s} n={size:4d} "
                  f"best-min={worst} mean-Gini={g}")


def table10_grid():
    print("\n== 10. Grid refinement (pairbonus, cap1/2 & eq0): "
          "share of allocation simplex ==")
    for total in (12, 24, 48):
        game = named_games(total)["pairbonus"]
        n_alloc = (total + 2) * (total + 1) // 2
        row = []
        for nname, norm in [("cap1/2", ("cap", F(1, 2))),
                            ("eq0", ("eq", F(0))),
                            ("eq1/6", ("eq", F(1, 6)))]:
            b = NormBeliefs.shared(norm, 3)
            bs = len(block_stable(game, b))
            ns = len(norm_stable(game, b))
            row.append(f"{nname} block {bs}/{n_alloc}="
                       f"{F(bs, n_alloc)} norm-stable {ns}")
        print(f"  T={total}: " + "  ".join(row))
    print("\n  Shapley values (T=24):")
    for gname, game in named_games(24).items():
        print(f"    {gname:10s} {shapley(game)}")


if __name__ == "__main__":
    table1_named()
    table2_census()
    table3_cap_sweep()
    table4_eq_sweep()
    table5_beliefs()
    table6_rules()
    table7_erosion()
    table8_n4()
    table9_inequality()
    table10_grid()
