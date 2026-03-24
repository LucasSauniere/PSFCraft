# Source Building

Tools for constructing polychromatic source dictionaries to pass to `calc_psf(source=...)`.

---

## build_polychromatic_star

```python
from psfcraft.utils import build_polychromatic_star
```

Builds a flux-weighted spectral source using Planck's black-body law.
No external dependencies required.

**Example:**

```python
from psfcraft.utils import build_polychromatic_star
import psfcraft

# G-star (5800 K) sampled at 7 wavelengths across the J band
src = build_polychromatic_star(temperature=5800, filter_name="J", sampling=7)

print(src["wavelengths"] * 1e6)   # wavelengths in µm
print(src["weights"])             # spectral flux (relative)

tel = psfcraft.NewtonianTelescope(version="1_3")
psf = tel.calc_psf(source=src, fov_pixels=64)
```

**Supported filters:**

| `filter_name` | Band | Wavelength range |
|---|---|---|
| `"Y"` | Y band | 950 – 1212 nm |
| `"J"` | J band | 1168 – 1567 nm |
| `"H"` | H band | 1522 – 2021 nm |

::: psfcraft.utils.build_polychromatic_star

---

## Filter constants

```python
from psfcraft import constants as csts

print(csts.FILTER_Y_CUTS)   # [950, 1212]  (nm)
print(csts.FILTER_J_CUTS)   # [1168, 1567] (nm)
print(csts.FILTER_H_CUTS)   # [1522, 2021] (nm)
```

::: psfcraft.constants
    options:
      filters:
        - "^FILTER_"
        - "^STELLAR_"
        - "^TELESCOPE_"
        - "^DETECTOR_"
