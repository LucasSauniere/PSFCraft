"""Generate polychromatic PSF databases without tip-tilt (Euclid commissioning).

Builds a WFE budget that zeroes out tip and tilt (Zernike orders 1 and 2)
so generated PSFs represent the optical aberrations only, with no
pointing jitter component.

Uses the Y filter at a fixed stellar temperature by default.

Usage
-----
    python scripts/gen_Comm_woTipTilt.py
    python scripts/gen_Comm_woTipTilt.py --temperature 5000 --n-psfs 500

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
"""
import argparse

from psfcraft.utils import PSF_Generator, build_wfe_budget, build_polychromatic_star
from psfcraft.constants import (
    DIAMETER_PRIMARY_MIRROR,
    DIAMETER_SECONDARY_MIRROR,
)

# Euclid pixel scale in arcsec/pixel
EUCLID_PIXEL_SCALE = 0.298  # arcsec/pixel


def parse_args():
    parser = argparse.ArgumentParser(
        description="Polychromatic PSF generation without tip-tilt (Euclid commissioning).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--optics-version", default="2",
                        help="Aperture version.")
    parser.add_argument("--size-psf", type=int, default=16,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=100,
                        help="Number of PSFs per database.")
    parser.add_argument("--temperature", type=float, default=1e4,
                        help="Stellar blackbody temperature in Kelvin.")
    parser.add_argument("--filter", default="Y", choices=["Y", "J", "H"],
                        help="Photometric filter band.")
    parser.add_argument("--spectrum-sampling", type=int, default=5,
                        help="Number of wavelength samples across the filter.")
    parser.add_argument("--oversampling", type=int, default=6,
                        help="Detector oversampling factor.")
    return parser.parse_args()


def main():
    args = parse_args()

    primary_radius = DIAMETER_PRIMARY_MIRROR / 2
    secondary_radius = DIAMETER_SECONDARY_MIRROR / 2
    fov_arcsec = args.size_psf * EUCLID_PIXEL_SCALE

    # Tip and tilt (orders 1 & 2) are zeroed out
    wfe_budget = build_wfe_budget([0, 0, 50, 36])

    source = build_polychromatic_star(
        temperature=args.temperature,
        filter_name=args.filter,
        sampling=args.spectrum_sampling,
    )

    psf_gen = PSF_Generator(
        optics_name="NewtonianTelescope",
        optics_version=args.optics_version,
        optics_primary_radius=primary_radius,
        optics_secondary_radius=secondary_radius,
        size_psf=args.size_psf,
        N_psfs=args.n_psfs,
        wfe_budget=wfe_budget,
        source=source,
        chromatism="poly",
        detector_oversampling=args.oversampling,
        fov_arcsec=fov_arcsec,
    )
    psf_gen.optical_system_initiator()
    psf_gen.obj.pixelscale = EUCLID_PIXEL_SCALE
    psf_gen.write_database_hdf5()
    print(f"Done: T={args.temperature} K, filter={args.filter}")


if __name__ == "__main__":
    main()
