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

## Documentation

The full documentation for **psfcraft** is available at [https://dispers.pages.in2p3.fr/psfcraft/](https://dispers.pages.in2p3.fr/psfcraft/).

## Installation

To get started with **psfcraft**, you can install it using `pip`:

```bash
pip install -e .
```

## Usage

```python
from psfcraft.utils import PSF_Generator

# # Allows to compute simulations on a single thread per CPU
# import os
# os.environ['OMP_NUM_THREADS'] = '1'

OPTICS_NAME_DEFAULT = 'NewtonianTelescope'
OPTICS_VERSION_DEFAULT = '1_9'
OPTICS_PRIMARY_RADIUS = 0.5
OPTICS_SECONDARY_RADIUS = 0.1

SIZE_PSF = 32
N_PSFS = int(1e4)
WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9, 5,5,5,5,5,5,5]

SOURCE_DEFAULT = 2e-7
CHROMATISM = 'mono'

FILTER_DEFAULT = None
SAMPLING_WL_DEFAULT = None

if __name__=="__main__":

    psf_gen = PSF_Generator(optics_name = OPTICS_NAME_DEFAULT,
                optics_version = OPTICS_VERSION_DEFAULT,
                optics_primary_radius = OPTICS_PRIMARY_RADIUS,
                optics_secondary_radius = OPTICS_SECONDARY_RADIUS,

                size_psf = SIZE_PSF,
                N_psfs = N_PSFS,
                wfe_budget = WFE_BUDGET,
                
                source = SOURCE_DEFAULT, 
                chromatism = CHROMATISM,

                filter = FILTER_DEFAULT, 
                sampling_wl = SAMPLING_WL_DEFAULT 
                )
    
    psf_gen.optical_system_initiator()
    psf_gen.generate_psf()
    psf_gen.write_database_hdf5()
```

## Support

Please use the gitlab issue tracker to report bugs or request features.

## Contributing

If you would like to contribute to the project, please follow these steps:
- Fork the repository
- Create a new branch (`git checkout -b feature`)
- Make your changes
- Commit your changes (`git commit -am 'Add new feature'`)
- Push to the branch (`git push origin feature`)
- Create a new Merge Request

## License

This project is licensed under the MIT License - see the [LICENSE.md](LICENSE.md) file for details.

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
