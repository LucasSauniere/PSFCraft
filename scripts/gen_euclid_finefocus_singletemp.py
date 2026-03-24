"""Generate a polychromatic PSF database for a single stellar temperature (Euclid fine-focus).

Designed for parallelisation across cluster jobs: each job processes one
temperature index from STELLAR_TEMPERATURES_MEAN.

Usage
-----
    python scripts/gen_euclid_finefocus_singletemp.py --temp-index 3
    python scripts/gen_euclid_finefocus_singletemp.py --temp-index 0 --filter J

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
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
        description="Single-temperature polychromatic PSF generation (Euclid fine-focus).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--temp-index", type=int, required=True,
        help=(
            f"Index into STELLAR_TEMPERATURES_MEAN "
            f"(0 to {len(STELLAR_TEMPERATURES_MEAN) - 1}). "
            f"Available temperatures: {list(STELLAR_TEMPERATURES_MEAN)}"
        ),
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
    return parser.parse_args()


def main():
    args = parse_args()

    n_temps = len(STELLAR_TEMPERATURES_MEAN)
    if not (0 <= args.temp_index < n_temps):
        raise SystemExit(
            f"Error: --temp-index must be between 0 and {n_temps - 1} "
            f"(got {args.temp_index})."
        )

    temperature = STELLAR_TEMPERATURES_MEAN[args.temp_index]
    print(f"Generating PSF database for temperature index {args.temp_index}: {temperature} K")

    primary_radius = DIAMETER_PRIMARY_MIRROR / 2
    secondary_radius = DIAMETER_SECONDARY_MIRROR / 2
    fov_arcsec = args.size_psf * DETECTOR_PIXEL_SCALE
    wfe_budget = [0, 1000, 1000, 100, 36, 36, 20, 20, 20, 20]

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
