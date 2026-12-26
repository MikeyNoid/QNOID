"""SmartSelect circuit optimisation engine."""

from .circuit_optimizer import (
    MCX_METHODS,
    select_candidates,
    recommend_mcx_variants,
)

__all__ = [
    "MCX_METHODS",
    "select_candidates",
    "recommend_mcx_variants",
]
