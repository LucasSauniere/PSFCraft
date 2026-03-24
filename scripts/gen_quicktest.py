"""Generate a small PSF database for quick sanity checks.

Generates N_psfs PSFs for a single stellar temperature using the
Euclid-like Newtonian telescope (version 2) and writes one HDF5 file.
Useful to verify the pipeline end-to-end before a full run.

Usage
-----
    python scripts/gen_quicktest.py
    python scripts/gen_quicktest.py --n-psfs 100 --temperature 6000 --filter Y
    python scripts/gen_quicktest.py --n-psfs 500 --size-psf 32 --output-dir /tmp/test

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
"""
import argparse

from psfcraft.utils import PSF_Generator, build_wfe_budget
from psfcraft.constants import (
    DIAMETER_PRIMARY_MIRROR,
    DIAMETER_SECONDARY_MIRROR,
    DETECTOR_PIXEL_SCALE,
    STELLAR_TEMPERATURES_MEAN,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate a small PSF database for quick sanity checks.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--optics-version", default="2",
                        help="Telescope aperture version.")
    parser.add_argument("--size-psf", type=int, default=16,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=100,
                        help="Number of PSFs to generate.")
    parser.add_argument("--temperature", type=float, default=STELLAR_TEMPERATURES_MEAN[0],
                        help="Stellar blackbody temperature in Kelvin.")
    parser.add_argument("--filter", default="Y", choices=["Y", "J", "H"],
                        help="Photometric filter band.")
    parser.add_argument("--spectrum-sampling", type=int, default=10,
                        help="Number of wavelength samples across the filter.")
    parser.add_argument("--oversampling", type=int, default=6,
                        help="Detector oversampling factor.")
    return parser.parse_args()


def main():
    args = parse_args()

    primary_radius = DIAMETER_PRIMARY_MIRROR / 2
    secondary_radius = DIAMETER_SECONDARY_MIRROR / 2
    fov_arcsec = args.size_psf * DETECTOR_PIXEL_SCALE
    wfe_budget = build_wfe_budget([0, 1000, 500, 100])

    source = {
        "temperature": args.temperature,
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
    print("Done.")


if __name__ == "__main__":
    main()
