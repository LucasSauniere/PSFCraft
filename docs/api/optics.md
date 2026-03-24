# Aperture & Optics

The `NewtonianTelescopeAperture` is a POPPY `CompoundAnalyticOptic` that models
the telescope entrance pupil: primary mirror, secondary obscuration, and spider struts.

---

## NewtonianTelescopeAperture

```python
from psfcraft.optics import NewtonianTelescopeAperture
```

This class is normally instantiated automatically inside `NewtonianTelescope`, but can
be used standalone to inspect or render the pupil mask:

```python
from psfcraft.optics import NewtonianTelescopeAperture
import matplotlib.pyplot as plt

aperture = NewtonianTelescopeAperture(
    optical_system_version="1_3",
    primary_radius=0.5,
    secondary_radius=0.1,
)
aperture.display()
plt.show()
```

### Available versions

| `optical_system_version` | Description |
|---|---|
| `"0"` | Circular aperture only |
| `"1_3"` | Secondary + 3 evenly-spaced arms |
| `"1_4"` | Secondary + 4 arms |
| `"1_5"` | Secondary + 5 arms |
| `"2"` | Euclid-like asymmetric 3-arm spider |
| `"3"` | Secondary obscuration, no arms |
| `"5"` | Hexagonal segmented primary |
| `"6"` | Annular aperture |

::: psfcraft.optics.NewtonianTelescopeAperture
