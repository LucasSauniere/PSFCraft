# Display & Metrics

Functions for visualising PSFs and measuring image quality.

---

## display_psf

```python
from psfcraft import display_psf
```

Plots a PSF image with log-stretch colour mapping.

```python
fig, ax = plt.subplots()
display_psf(psf, ax=ax, title="My PSF", colorbar=True)
```

::: psfcraft.utils.display_psf

---

## display_ee

```python
from psfcraft import display_ee
```

Plots the Encircled Energy (EE) curve as a function of radius.

```python
display_ee(psf)
```

::: psfcraft.utils.display_ee

---

## measure_ee

```python
from psfcraft import measure_ee
```

Returns a callable `f(r)` that gives the EE fraction within radius `r` (arcsec).

```python
ee_func = measure_ee(psf)
print(f"EE50: {ee_func(0.15):.3f}")   # fraction within 0.15 arcsec

# Sweep radii
import numpy as np
radii = np.linspace(0.05, 0.5, 50)
ee_curve = [ee_func(r) for r in radii]
```

::: poppy.measure_ee

---

## measure_centroid

```python
from psfcraft.utils import measure_centroid
```

::: psfcraft.utils.measure_centroid
