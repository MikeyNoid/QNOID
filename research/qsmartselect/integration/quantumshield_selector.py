"""Compatibility imports for historical QuantumShield workflows."""

try:
    from core.circuit_optimizer import (
        MCX_METHODS,
        select_candidates,
        recommend_mcx_variants,
    )
except ModuleNotFoundError:
    from ..core.circuit_optimizer import (
        MCX_METHODS,
        select_candidates,
        recommend_mcx_variants,
    )

__all__ = [
    "MCX_METHODS",
    "select_candidates",
    "recommend_mcx_variants",
]
