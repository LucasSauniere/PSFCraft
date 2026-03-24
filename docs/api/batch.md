# Batch Generation

Tools for designing WFE budgets and generating large PSF datasets (e.g. for ML training).

---

## build_wfe_budget

```python
from psfcraft.utils import build_wfe_budget
```

Converts a radial WFE budget into a flat list used by `generate_coefficients`.

Each entry `budget[i]` is repeated `i+1` times, reflecting the increasing number of
Zernike modes per radial order:

| Radial order | # modes | Typical budget (nm) |
|---|---|---|
| 0 (piston) | 1 | 0 |
| 1 (tip/tilt) | 2 | 100 |
| 2 (defocus, astig) | 3 | 50 |
| 3 (coma, trefoil) | 4 | 36 |
| 4 | 5 | 18 |

```python
from psfcraft.utils import build_wfe_budget

budget = build_wfe_budget([0, 100, 50, 36, 18, 9, 5])
print(budget)
# [0, 100, 100, 50, 50, 50, 36, 36, 36, 36, ...]
```

::: psfcraft.utils.build_wfe_budget

---

## generate_coefficients

```python
from psfcraft.utils import generate_coefficients
```

Draws a random Zernike coefficient vector respecting a given WFE budget.

```python
from psfcraft.utils import build_wfe_budget, generate_coefficients
import numpy as np

budget = build_wfe_budget([0, 100, 50, 36, 18, 9, 5])
rng = np.random.default_rng(42)

# Generate one random coefficient set
coefs = generate_coefficients(budget, rng=rng)
print(coefs)  # array in metres RMS, length = len(budget)
```

::: psfcraft.utils.generate_coefficients

---

## PSF_Generator

High-level batch generation engine. Handles parallelism, FITS output,
and HDF5 dataset writing.

```python
from psfcraft.utils import PSF_Generator

gen = PSF_Generator(
    optics_name="NewtonianTelescope",
    optics_version="1_3",
    size_psf=32,
)
gen.run(n_psfs=1000, output_path="dataset.h5")
```

::: psfcraft.utils.PSF_Generator
