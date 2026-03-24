# Telescope Models

The `NewtonianTelescope` class is the main entry point for PSF simulation.
It inherits from `GenericTelescope`, which provides the POPPY integration layer.

---

## NewtonianTelescope

```python
from psfcraft import NewtonianTelescope
```

**Minimal example:**

```python
tel = NewtonianTelescope(version="1_3")
tel.pixelscale = 0.1   # arcsec/pixel
psf = tel.calc_psf(monochromatic=1.2e-6, fov_pixels=64)
```

**With wavefront errors:**

```python
import numpy as np
wfe = np.zeros(15)
wfe[3] = 50e-9    # 50 nm RMS defocus (Noll index 4)
wfe[6] = 100e-9   # 100 nm RMS coma (Noll index 7)

tel = NewtonianTelescope(version="1_3", wfe_coefficients=wfe)
psf = tel.calc_psf(monochromatic=1.2e-6, fov_pixels=64)
```

::: psfcraft.psfcraft_core.NewtonianTelescope

---

## GenericTelescope

Base class — extend this to implement custom telescope geometries.

::: psfcraft.psfcraft_core.GenericTelescope
