"""Generate polychromatic PSF databases for all stellar temperatures (Euclid fine-focus).

Iterates over all stellar temperatures defined in STELLAR_TEMPERATURES_MEAN and
produces one HDF5 database per temperature.  Designed for the Euclid fine-focus
WFE regime (tighter aberration budget than raw-focus).

Use gen_euclid_finefocus_singletemp.py to generate a single temperature —
useful when parallelising across cluster jobs.

Usage
-----
    python scripts/gen_euclid_finefocus.py
    python scripts/gen_euclid_finefocus.py --filter J --n-psfs 5000
    python scripts/gen_euclid_finefocus.py --reverse

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
    One file per stellar temperature.
"""
import argparse

from psfcraft.utils import PSF_Generator
from psfcraft.constants import (
    DIAMETER_PRIMARY_MIRROR,
    DIAMETER_SECONDARY_MIRROR,
    DETECTOR_PIXEL_SCALE,
    STELLAR_TEMPERATURES_MEAN,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Polychromatic PSF generation for all stellar temperatures (Euclid fine-focus).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--optics-version", default="2",
                        help="Aperture version.")
    parser.add_argument("--size-psf", type=int, default=16,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=10_000,
                        help="Number of PSFs per database.")
    parser.add_argument("--filter", default="Y", choices=["Y", "J", "H"],
                        help="Photometric filter band.")
    parser.add_argument("--spectrum-sampling", type=int, default=11,
                        help="Number of wavelength samples across the filter.")
    parser.add_argument("--oversampling", type=int, default=6,
                        help="Detector oversampling factor.")
    parser.add_argument("--reverse", action="store_true",
                        help="Process temperatures from coldest to hottest.")
    return parser.parse_args()


def main():
    args = parse_args()

    primary_radius = DIAMETER_PRIMARY_MIRROR / 2
    secondary_radius = DIAMETER_SECONDARY_MIRROR / 2
    fov_arcsec = args.size_psf * DETECTOR_PIXEL_SCALE
    wfe_budget = [0, 1000, 1000, 100, 36, 36, 20, 20, 20, 20]

    temperatures = STELLAR_TEMPERATURES_MEAN[::-1] if args.reverse else STELLAR_TEMPERATURES_MEAN

    for temperature in temperatures:
        source = {
            "temperature": temperature,
            "filter": args.filter,
            "sampling": args.spectrum_sampling,
        }
        psf_gen = PSF_Generator(
            optics_name="NewtonianTelescope",
            optics_version=args.optics_version,
            optics_primary_radius=primary_radius,
            optics_secondary_radius=secondary_radius,
            size_psf=args.size_psf,
            N_psfs=args.n_psfs,
            wfe_budget=wfe_budget,
            source=source,
            detector_oversampling=args.oversampling,
            fov_arcsec=fov_arcsec,
        )
        psf_gen.optical_system_initiator()
        psf_gen.write_database_hdf5()
        print(f"Done: T={temperature} K")


if __name__ == "__main__":
    main()
