"""Shared fixtures and configuration for the psfcraft test suite."""
import numpy as np
import pytest


@pytest.fixture(autouse=True)
def fix_random_seed():
    """Fix NumPy random seed for every test to ensure determinism."""
    np.random.seed(42)
    yield


# ── Minimal valid inputs reused across tests ─────────────────────────────────

SMALL_WFE_BUDGET = [0, 100, 50, 36]          # 4 radial orders → 10 coefficients
MONO_SOURCE      = 1.0e-6                     # 1 µm monochromatic wavelength (m)
POLY_SOURCE      = {"temperature": 6000.0, "filter": "Y", "sampling": 5}

OPTICS_VERSION   = "1"                        # simplest non-trivial aperture
PRIMARY_RADIUS   = 0.5                        # metres
SECONDARY_RADIUS = 0.1                        # metres
SIZE_PSF         = 8                          # tiny stamp – fast computation
N_PSFS           = 2                          # minimal batch
