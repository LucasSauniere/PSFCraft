# PSFCraft : Python Module for Point Spread Function (PSF) Simulation

## Overview

**psfcraft** is a Python module designed to facilitate Point Spread Function (PSF) simulation and analysis. Whether you're working with optical systems, astronomical data, or any field requiring precise image analysis, psfcraft provides an intuitive and versatile toolkit. It allows you to create, modify, analyze, and visualize PSFs for various applications.

![image info](images/Zernike_PSF_Line.png)

## Features

- **PSF Generation**: Create accurate PSFs for optical systems with various apertures, wavelengths, and aberrations.

- **Aberration Modeling**: Implement optical aberrations using Zernike polynomials, making it ideal for simulating real-world optical systems.

- **Image Analysis**: Analyze PSFs, including calculating resolution, contrast, and other image quality metrics.

- **Noise Modeling**: Add noise to simulate the effects of noise in optical imaging, making your simulations more realistic.

- **Customization**: Tweak PSF parameters to match your specific requirements, allowing for a wide range of applications.

- **Vignetting and Centering Analysis**: Study and correct vignetting effects and optical system centering using real mission data.

## Getting Started

To get started with **psfcraft**, you can install it using `pip`:

```bash
pip install psfcraft
````

## PSFCraft WebUI

An interactive, browser-based PSF visualisation tool distributed as a **single static HTML file** with no external dependencies. It runs entirely client-side and is suitable for presentations, outreach, and quick optical exploration.

**Features:**
- Real-time PSF rendering with Zernike aberration sliders (defocus, astigmatism, coma, trefoil, spherical)
- Aperture mask and wavefront error (WFE) map views
- **Split mode** — two independent optical systems displayed side by side
- **Decomp mode** — one PSF tile per Zernike term (isolated contribution)
- Detector noise simulation (Poisson shot + Gaussian read noise)
- Multiple colormaps, log/linear intensity scale, pixel binning

**Usage (local):**
```bash
open webui/psfcraft-webui.html   # macOS
xdg-open webui/psfcraft-webui.html  # Linux
```
Or visit the deployed version at `/webui` on the GitLab Pages documentation site.

See the [WebUI documentation](webui.md) for the full technical reference.

## Build the documentation

The documentaion is build with Python and [`mkdocs`](http://mkdocs.org).

This website has been created from the design of the [machine-learning@in2p3.fr website](mlin2p3).
Thank you to Alexandre and David for sharing the sources.

[mlin2p3]: https://gitlab.in2p3.fr/machine-learning/machine-learning.pages.in2p3.fr

### Local setup

- Create a virtual environment (optional but recommended)
    ```sh
    python -m venv venv
    source venv/bin/activate
    ```
- Install the dependencies
    ```sh
    python -m pip install -r requirements.txt
    ```

### Local build

- Build website with live-reloading server for development
    ```sh
    mkdocs serve
    ```
- Strict building of the website (check)
    ```sh
    make test
    ```
- Build the website 
    ```sh
    make build
    ```
