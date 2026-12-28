"""coopnorm-lab: exact census of social norms in cooperative games."""

from .core import (  # noqa: F401
    Game, NormBeliefs, accept, block_stable, can_block, census_pair_games,
    compositions, core, core_and_norm, erode_cap, gini, members,
    named_games, norm_stable, observation_erosion, regimes, set_stats,
    shapley,
)

__version__ = "0.1.0"
