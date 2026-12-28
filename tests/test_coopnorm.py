import os
import sys
import unittest
from fractions import Fraction
from itertools import product

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from coopnorm import (  # noqa: E402
    Game, NormBeliefs, accept, block_stable, can_block, census_pair_games,
    compositions, core, core_and_norm, erode_cap, gini, named_games,
    norm_stable, observation_erosion, regimes, shapley,
)

F = Fraction
GAMES = named_games(24)


def shared(norm):
    return NormBeliefs.shared(norm, 3)


class TestBasics(unittest.TestCase):
    def test_compositions_count(self):
        self.assertEqual(len(list(compositions(24, 3))), 325)
        self.assertEqual(len(list(compositions(24, 4))), 2925)

    def test_core_sizes(self):
        self.assertEqual(len(core(GAMES["majority"])), 0)
        self.assertEqual(core(GAMES["apex"]), [(24, 0, 0)])
        self.assertEqual(len(core(GAMES["unanimity"])), 325)
        self.assertEqual(len(core(GAMES["pairbonus"])), 0)
        self.assertEqual(len(core(GAMES["asym"])), 15)

    def test_shapley(self):
        self.assertEqual(shapley(GAMES["apex"]), (F(16), F(4), F(4)))
        self.assertEqual(shapley(GAMES["pairbonus"]), (F(8), F(8), F(8)))
        self.assertEqual(shapley(GAMES["asym"]),
                         (F(28, 3), F(28, 3), F(16, 3)))
        for game in GAMES.values():
            self.assertEqual(sum(shapley(game)), 24)

    def test_singleton_exempt(self):
        # cap 1/2 would forbid a singleton taking all; exempt by design
        self.assertTrue(accept(("cap", F(1, 2)), (24,), [0]))
        self.assertFalse(accept(("cap", F(1, 2)), (18, 6), [0, 1]))
        self.assertTrue(accept(("cap", F(1, 2)), (12, 12), [0, 1]))

    def test_gini(self):
        self.assertEqual(gini((8, 8, 8)), 0)
        self.assertEqual(gini((24, 0, 0)), F(2, 3))


class TestRegimes(unittest.TestCase):
    def test_block_stable_contains_core(self):
        for norm in [("eq", F(0)), ("cap", F(1, 2)), ("floor", F(1, 6)),
                     ("ratio", 2)]:
            for game in census_pair_games():
                self.assertTrue(set(core(game)) <=
                                set(block_stable(game, shared(norm))))

    def test_cap_below_half_disables_pairs(self):
        # cap < 1/2: no pair allocation is acceptable, so no pair can
        # block; every allocation is block-stable in every game
        for game in GAMES.values():
            self.assertEqual(len(block_stable(game, shared(("cap", F(5, 12))))),
                             325)

    def test_majority_never_rescued(self):
        for norm in [("eq", F(0)), ("cap", F(1, 2)), ("floor", F(1, 6)),
                     ("ratio", 2), ("eq", F(1, 6))]:
            self.assertEqual(block_stable(GAMES["majority"], shared(norm)), [])

    def test_pairbonus_cap_shifts(self):
        b = shared(("cap", F(1, 2)))
        self.assertEqual(len(block_stable(GAMES["pairbonus"], b)), 45)
        self.assertEqual(len(norm_stable(GAMES["pairbonus"], b)), 27)
        self.assertEqual(core(GAMES["pairbonus"]), [])

    def test_apex_norm_stable_empty(self):
        # core point (24,0,0) violates every norm here, and every
        # norm-acceptable allocation is acceptably blocked
        for norm in [("eq", F(0)), ("cap", F(1, 2)), ("floor", F(1, 6)),
                     ("ratio", 2)]:
            self.assertEqual(norm_stable(GAMES["apex"], shared(norm)), [])
            self.assertGreater(len(block_stable(GAMES["apex"], shared(norm))), 0)

    def test_census_regime_counts(self):
        games = census_pair_games()
        for norm, disjoint, rescue in [(("cap", F(1, 2)), 22, 19),
                                       (("eq", F(0)), 0, 19),
                                       (("floor", F(1, 6)), 0, 0)]:
            d = r = 0
            for game in games:
                reg = regimes(game, shared(norm))
                d += reg["disjoint_from_core"]
                r += reg["rescues_empty_core"]
            self.assertEqual((d, r), (disjoint, rescue))

    def test_floor_never_rescues(self):
        for game in census_pair_games():
            if not core(game):
                self.assertEqual(
                    block_stable(game, shared(("floor", F(1, 6)))), [])


class TestBeliefs(unittest.TestCase):
    def test_majority_equals_unanimous_for_pairs(self):
        # strict majority of a 2-player coalition is both members
        beliefs = [("cap", F(1, 2)), ("cap", F(1, 2)), ("cap", F(1))]
        for game in GAMES.values():
            self.assertEqual(
                block_stable(game, NormBeliefs(beliefs, "unanimous")),
                block_stable(game, NormBeliefs(beliefs, "majority")))

    def test_any_rule_collapses_expansion(self):
        beliefs = [("cap", F(1, 2)), ("cap", F(1, 2)), ("cap", F(1))]
        game = GAMES["pairbonus"]
        self.assertEqual(len(block_stable(
            game, NormBeliefs(beliefs, "unanimous"))), 45)
        self.assertEqual(block_stable(game, NormBeliefs(beliefs, "any")), [])

    def test_two_strict_believers_suffice(self):
        # pairbonus: profiles with >=2 caps of 1/2 give maximal rescue
        game = GAMES["pairbonus"]
        for caps in product([F(1, 2), F(2, 3), F(1)], repeat=3):
            b = NormBeliefs([("cap", c) for c in caps])
            if sum(c == F(1, 2) for c in caps) >= 2:
                self.assertEqual(len(block_stable(game, b)), 45)
            if sum(c == F(1, 2) for c in caps) == 0:
                self.assertEqual(block_stable(game, b), [])


class TestErosion(unittest.TestCase):
    def test_block_stable_monotone_in_cap(self):
        caps = [F(1, 3), F(5, 12), F(1, 2), F(7, 12), F(2, 3), F(3, 4), F(1)]
        for game in GAMES.values():
            sizes = [row[1] for row in erode_cap(game, caps)]
            self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_norm_stable_not_monotone(self):
        caps = [F(1, 3), F(5, 12), F(1, 2), F(7, 12), F(2, 3), F(1)]
        rows = erode_cap(GAMES["asym"], caps)
        ns = [row[2] for row in rows]
        self.assertEqual(ns, [1, 28, 47, 59, 33, 15])

    def test_observation_erosion_stops_at_observed(self):
        obs = [((9, 3), [0, 1])] * 6
        traj = observation_erosion(None, "cap", F(1, 2), F(1, 12), obs)
        self.assertEqual(traj[-1], F(3, 4))  # exactly the observed share
        self.assertEqual(traj, sorted(traj))


class TestGridAndN4(unittest.TestCase):
    def test_grid_artifact_T12(self):
        # T=12: pair value 9 is odd, equal split 4.5 off-grid, so the
        # cap-1/2 norm spuriously blocks every deviation
        game = named_games(12)["pairbonus"]
        self.assertEqual(len(block_stable(game, shared(("cap", F(1, 2))))), 91)
        game24 = named_games(24)["pairbonus"]
        self.assertEqual(len(block_stable(game24, shared(("cap", F(1, 2))))), 45)

    def test_n4_majority(self):
        game = Game.symmetric(4, 24, {0: 0, 1: 0, 2: 0, 3: 24, 4: 24})
        self.assertEqual(core(game), [])
        b = NormBeliefs.shared(("eq", F(0)), 4)
        self.assertEqual(len(block_stable(game, b)), 504)
        self.assertEqual(norm_stable(game, b), [])
        b2 = NormBeliefs.shared(("cap", F(1, 2)), 4)
        self.assertEqual(block_stable(game, b2), [])

    def test_can_block_weak(self):
        game = GAMES["pairbonus"]
        # (8,8,8): pair deviation (9,9) weakly dominates -> blocks
        self.assertTrue(can_block(game, (8, 8, 8), 0b011))
        # but (9,9) is the only cap-1/2 deviation and it does dominate,
        # so equal split is not norm-stable under cap either
        self.assertTrue(can_block(game, (8, 8, 8), 0b011,
                                  shared(("cap", F(1, 2)))))
        # (0,12,12): pair (1,2) already gets 24 >= 18, pairs with 0
        # would need player 1 or 2 to accept <= 9 < 12 under cap
        self.assertFalse(can_block(game, (0, 12, 12), 0b011,
                                    shared(("cap", F(1, 2)))))


if __name__ == "__main__":
    unittest.main()
