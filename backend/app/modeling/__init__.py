"""Governed predictive and causal evidence capabilities.

Heavy model libraries are deliberately imported only by worker/evaluation entry
points. Importing :mod:`app.modeling` is safe inside the FastAPI web process.
"""

from .contracts import CausalEvidence, DatasetContract, ModelEvidence
from .governance import GovernanceCatalog, GovernanceError

__all__ = [
    "CausalEvidence",
    "DatasetContract",
    "GovernanceCatalog",
    "GovernanceError",
    "ModelEvidence",
]
