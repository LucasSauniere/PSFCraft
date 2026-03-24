"""Generate monochromatic PSF databases at Euclid/Zemax wavelengths.

Uses the wavelength grid derived from Zemax simulations of the Euclid VIS/NISP
instrument.  Each wavelength produces its own HDF5 database.

Usage
-----
    python scripts/generation_Euclid_Zemax.py
    python scripts/generation_Euclid_Zemax.py --n-psfs 500 --oversampling 4

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
    One file per Zemax wavelength.
"""
import argparse

import numpy as np

from psfcraft.utils import PSF_Generator
from psfcraft.constants import DIAMETER_PRIMARY_MIRROR, DIAMETER_SECONDARY_MIRROR

# Zemax wavelength grid (µm → m): 27 wavelengths covering 0.965–1.988 µm
_ZEMAX_WL_UM = np.array([
    1.5513, 1.6058, 1.6604, 1.7149, 1.7695, 1.8240, 1.8786, 1.9332, 1.9877,
    1.1918, 1.2355, 1.2792, 1.3228, 1.3665, 1.4102, 1.4538, 1.4975, 1.5412,
    0.9653, 0.9940, 1.0227, 1.0513, 1.0800, 1.1087, 1.1373, 1.1660, 1.1947,
])
ZEMAX_WAVELENGTHS = _ZEMAX_WL_UM * 1e-6  # metres


def parse_args():
    parser = argparse.ArgumentParser(
        description="Monochromatic PSF generation at Euclid/Zemax wavelengths.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--optics-version", default="2",
                        help="Aperture version.")
    parser.add_argument("--size-psf", type=int, default=32,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=10_000,
                        help="Number of PSFs per database.")
    parser.add_argument("--oversampling", type=int, default=2,
                        help="Detector oversampling factor.")
    parser.add_argument("--pixel-scale", type=float, default=0.298,
                        help="Detector pixel scale in arcsec/pixel.")
    return parser.parse_args()


def main():
    args = parse_args()

    primary_radius = DIAMETER_PRIMARY_MIRROR / 2
    secondary_radius = DIAMETER_SECONDARY_MIRROR / 2
    fov_arcsec = args.size_psf * args.pixel_scale
    wfe_budget = [0, 100, 100, 50, 50, 50]

    for wavelength in ZEMAX_WAVELENGTHS:
        psf_gen = PSF_Generator(
            optics_name="NewtonianTelescope",
            optics_version=args.optics_version,
            optics_primary_radius=primary_radius,
            optics_secondary_radius=secondary_radius,
            size_psf=args.size_psf,
            N_psfs=args.n_psfs,
            wfe_budget=wfe_budget,
            source=wavelength,
            chromatism="mono",
            detector_oversampling=args.oversampling,
            fov_arcsec=fov_arcsec,
        )
        psf_gen.optical_system_initiator()
        psf_gen.write_database_hdf5()
        print(f"Done: λ={wavelength * 1e6:.4f} µm")


if __name__ == "__main__":
    main()
