"""Exact census of social norms in cooperative games.

Model (this lab's own formalisation, inspired by arXiv:2612.38165;
only the abstract was read):

- A cooperative game: players 0..n-1, characteristic function v on
  coalition bitmasks, grand-coalition value v(N) = T units.
- Allocations are integer compositions of T (a grid with step 1/T of
  the total).  Everything is exact integer / Fraction arithmetic.
- A *norm* is a predicate on an allocation inside a coalition,
  expressed in shares of that coalition's total, so it is
  scale-free.  Singleton coalitions are exempt (there is no division
  to govern), which preserves individual rationality.
- Three stable sets are compared against the core:
    core          : no coalition can weakly block (standard).
    block-stable  : no coalition has a *norm-acceptable* weakly
                    blocking deviation.  Norms only deter deviations,
                    so this set always contains the core (expansion).
    norm-stable   : block-stable AND the final allocation itself is
                    norm-acceptable.  This can shrink the core, or be
                    disjoint from it (strictly different).
    core-and-norm : core intersect norm-acceptable (pure restriction).
- Beliefs may be heterogeneous: each player holds their own norm;
  a deviation is acceptable under an aggregation rule over the
  deviating members' beliefs (unanimous / majority / any), and the
  final allocation must satisfy every player's belief.
- Erosion: observing a formed coalition whose allocation violates
  the norm widens the tolerance parameter one step; the stable sets
  are tracked as the norm erodes.
"""

from fractions import Fraction
from itertools import combinations, product


# ---------------------------------------------------------------- games

def compositions(total, n):
    """All n-tuples of nonnegative ints summing to total."""
    if n == 1:
        yield (total,)
        return
    for a in range(total + 1):
        for rest in compositions(total - a, n - 1):
            yield (a,) + rest


def members(mask, n):
    return [i for i in range(n) if mask >> i & 1]


class Game:
    """Characteristic function given as dict mask -> int value."""

    def __init__(self, n, values):
        self.n = n
        self.values = dict(values)
        self.total = self.values[(1 << n) - 1]

    def v(self, mask):
        return self.values.get(mask, 0)

    @classmethod
    def from_pairs(cls, total, pair_values, singles=None):
        """n=3 game from {(i,j): v} plus singleton values."""
        singles = singles or (0, 0, 0)
        values = {0b111: total}
        for i in range(3):
            values[1 << i] = singles[i]
        for (i, j), val in pair_values.items():
            values[(1 << i) | (1 << j)] = val
        return cls(3, values)

    @classmethod
    def symmetric(cls, n, total, by_size):
        """v(S) depends only on |S|; by_size maps size -> value."""
        values = {}
        for mask in range(1 << n):
            values[mask] = by_size[bin(mask).count("1")]
        values[(1 << n) - 1] = total
        return cls(n, values)


def named_games(total=24):
    """Handful of textbook-flavoured 3-player games, scaled to total."""
    t = total
    return {
        # any pair takes everything: empty core, norms cannot rescue
        "majority": Game.from_pairs(t, {(0, 1): t, (0, 2): t, (1, 2): t}),
        # player 0 is apex: core is the single point (t,0,0)
        "apex": Game.from_pairs(t, {(0, 1): t, (0, 2): t, (1, 2): 0}),
        # glove-like: pairs with player 0 worth t/2, pair (1,2) worthless
        "glove": Game.from_pairs(t, {(0, 1): t // 2, (0, 2): t // 2, (1, 2): 0}),
        # only the grand coalition produces anything
        "unanimity": Game.from_pairs(t, {(0, 1): 0, (0, 2): 0, (1, 2): 0}),
        # every pair worth 3t/4: empty core, but close
        "pairbonus": Game.from_pairs(
            t, {(0, 1): 3 * t // 4, (0, 2): 3 * t // 4, (1, 2): 3 * t // 4}),
        # asymmetric pair values
        "asym": Game.from_pairs(
            t, {(0, 1): 5 * t // 6, (0, 2): t // 2, (1, 2): t // 2}),
    }


# ---------------------------------------------------------------- norms
# A norm is a tuple (kind, param...).  accept(norm, y, mem) decides
# whether allocation y (tuple aligned with member list mem) inside a
# coalition is acceptable.  Shares are Fractions of sum(y).

def accept(norm, y, mem):
    tot = sum(y)
    if tot == 0 or len(y) == 1:
        return True
    kind = norm[0]
    if kind == "eq":        # universal/prescriptive equality tolerance
        return Fraction(max(y) - min(y), tot) <= norm[1]
    if kind == "cap":       # moral cap: nobody takes more than share c
        return Fraction(max(y), tot) <= norm[1]
    if kind == "floor":     # moral floor: nobody below share f
        return Fraction(min(y), tot) >= norm[1]
    if kind == "ratio":     # max <= r * min
        return max(y) <= norm[1] * min(y)
    if kind == "rolecap":   # role norm: per-player share caps
        caps = norm[1]
        return all(Fraction(y[k], tot) <= caps[mem[k]]
                   for k in range(len(mem)))
    if kind == "band":      # prescriptive band [lo, hi] on every share
        lo, hi = norm[1], norm[2]
        return all(lo <= Fraction(v, tot) <= hi for v in y)
    raise ValueError(norm)


def _pareto_maximal(points):
    """Keep points not weakly dominated by another point."""
    keep = []
    for p in points:
        if any(all(q[k] >= p[k] for k in range(len(p))) and q != p
               for q in points):
            continue
        keep.append(p)
    return keep


class NormBeliefs:
    """Per-player norms plus an aggregation rule for deviations.

    rule: 'unanimous' (every deviating member's belief accepts),
          'majority'  (strict majority of members accept),
          'any'       (at least one member accepts).
    The final allocation must be accepted by every player.
    A single shared norm is the special case beliefs = [norm]*n.
    """

    def __init__(self, beliefs, rule="unanimous"):
        self.beliefs = list(beliefs)
        self.rule = rule
        self._dev_cache = {}

    @classmethod
    def shared(cls, norm, n):
        return cls([norm] * n)

    def deviation_acceptable(self, y, mem):
        votes = [accept(self.beliefs[mem[k]], y, mem)
                 for k in range(len(mem))]
        if self.rule == "unanimous":
            return all(votes)
        if self.rule == "any":
            return any(votes)
        if self.rule == "majority":
            return 2 * sum(votes) > len(votes)
        raise ValueError(self.rule)

    def final_acceptable(self, x):
        mem = list(range(len(x)))
        return all(accept(b, x, mem) for b in self.beliefs)

    def deviations(self, game, mask):
        """Pareto-maximal acceptable deviations of coalition mask."""
        key = (id(game), mask)
        if key not in self._dev_cache:
            mem = members(mask, game.n)
            tot = game.v(mask)
            pts = [y for y in compositions(tot, len(mem))
                   if self.deviation_acceptable(y, mem)]
            self._dev_cache[key] = (mem, _pareto_maximal(pts))
        return self._dev_cache[key]


# ------------------------------------------------------------- stability

def can_block(game, x, mask, beliefs=None):
    """Weak blocking: y >= x on the coalition, y != x on it, sum v(S).

    With beliefs=None this is material blocking (core).  Otherwise the
    deviation y must also be norm-acceptable.
    """
    mem = members(mask, game.n)
    tot = game.v(mask)
    if sum(x[i] for i in mem) >= tot:
        return False
    if beliefs is None:
        return True
    _, devs = beliefs.deviations(game, mask)
    xs = tuple(x[i] for i in mem)
    return any(all(y[k] >= xs[k] for k in range(len(mem))) and y != xs
               for y in devs)


def core(game):
    n = game.n
    return [x for x in compositions(game.total, n)
            if all(sum(x[i] for i in members(mask, n)) >= game.v(mask)
                   for mask in range(1, (1 << n) - 1))]


def block_stable(game, beliefs):
    n = game.n
    return [x for x in compositions(game.total, n)
            if not any(can_block(game, x, mask, beliefs)
                       for mask in range(1, (1 << n) - 1))]


def norm_stable(game, beliefs):
    return [x for x in block_stable(game, beliefs)
            if beliefs.final_acceptable(x)]


def core_and_norm(game, beliefs):
    return [x for x in core(game) if beliefs.final_acceptable(x)]


def regimes(game, beliefs):
    """Classify how the norm moves the stable set vs the core."""
    c = set(core(game))
    b = set(block_stable(game, beliefs))
    s = set(norm_stable(game, beliefs))
    return {
        "core": len(c),
        "block_stable": len(b),
        "norm_stable": len(s),
        "core_and_norm": len(core_and_norm(game, beliefs)),
        "expands": c < b,
        "rescues_empty_core": not c and bool(b),
        "restricts": bool(c) and len(core_and_norm(game, beliefs)) < len(c),
        "disjoint_from_core": bool(s) and not (s & c),
        "norm_stable_empty_core_nonempty": bool(c) and not s,
    }


# ------------------------------------------------------- census helpers

def census_pair_games(total=24, pair_values=(0, 6, 12, 18, 24)):
    """All 3-player games with pair values in the given set, singles 0."""
    games = []
    for pv in product(pair_values, repeat=3):
        games.append(Game.from_pairs(
            total, {(0, 1): pv[0], (0, 2): pv[1], (1, 2): pv[2]}))
    return games


def shapley(game):
    """Exact Shapley value as Fractions (grid-independent)."""
    n = game.n
    phi = [Fraction(0)] * n
    from math import factorial
    for i in range(n):
        others = [j for j in range(n) if j != i]
        for r in range(n):
            for s in combinations(others, r):
                mask = sum(1 << j for j in s)
                w = Fraction(factorial(r) * factorial(n - r - 1),
                             factorial(n))
                phi[i] += w * (game.v(mask | (1 << i)) - game.v(mask))
    return tuple(phi)


def gini(x):
    n = len(x)
    tot = sum(x)
    if tot == 0:
        return Fraction(0)
    return Fraction(sum(abs(a - b) for a in x for b in x),
                    2 * n * tot)


def set_stats(allocs):
    """(size, min possible worst share, mean Gini) as exact values."""
    if not allocs:
        return (0, None, None)
    return (len(allocs),
            max(min(x) for x in allocs),
            sum(gini(x) for x in allocs) / len(allocs))


# ---------------------------------------------------------------- erosion

def erode_cap(game, caps):
    """Track stable sets as a cap norm erodes (cap widens step by step).

    caps: increasing sequence of Fraction caps.  Returns list of
    (cap, |block-stable|, |norm-stable|, |core|) rows.
    """
    c = len(core(game))
    rows = []
    for cap in caps:
        beliefs = NormBeliefs.shared(("cap", cap), game.n)
        rows.append((cap, len(block_stable(game, beliefs)),
                     len(norm_stable(game, beliefs)), c))
    return rows


def observation_erosion(game, norm_kind, start, step, observed):
    """Belief updating from observed formed coalitions.

    The tolerance parameter starts at `start`; each observed
    allocation (inside some coalition, given as (y, mem)) that
    violates the current norm widens the parameter by `step`
    (the norm erodes to accommodate what was seen).  Returns the
    parameter trajectory.
    """
    param = start
    traj = [param]
    for y, mem in observed:
        if not accept((norm_kind, param), y, mem):
            param = param + step
        traj.append(param)
    return traj
