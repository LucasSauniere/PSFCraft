"""Generate monochromatic PSF databases at near-infrared wavelengths (Euclid-like geometry).

Uses the Euclid primary mirror dimensions (D=1.2 m) and sweeps wavelengths in
the near-infrared range (900–1900 nm by default) with aperture version 2.

Usage
-----
    python scripts/gen_newtonian_ir.py
    python scripts/gen_newtonian_ir.py --wl-start 900 --wl-stop 1900 --wl-step 50
    python scripts/gen_newtonian_ir.py --n-psfs 50000 --pixel-scale 0.1

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v2/<filename>.hdf5
    One file per wavelength.
"""
import argparse
import numpy as np

from psfcraft.utils import PSF_Generator, build_wfe_budget
from psfcraft.constants import GRISM_BGS_CUTS, GRISM_RGS_CUTS


def parse_args():
    parser = argparse.ArgumentParser(
        description="Near-IR monochromatic PSF sweep (Euclid-like geometry).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--primary-diameter", type=float, default=1.2,
                        help="Primary mirror diameter in metres.")
    parser.add_argument("--secondary-diameter", type=float, default=0.398,
                        help="Secondary mirror diameter in metres.")
    parser.add_argument("--optics-version", default="2",
                        help="Aperture version.")
    parser.add_argument("--size-psf", type=int, default=32,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=100_000,
                        help="Number of PSFs per database.")
    parser.add_argument("--wl-start", type=float, default=900,
                        help="Start wavelength in nm.")
    parser.add_argument("--wl-stop", type=float, default=1900,
                        help="Stop wavelength in nm (inclusive).")
    parser.add_argument("--wl-step", type=float, default=50,
                        help="Wavelength step in nm.")
    parser.add_argument("--pixel-scale", type=float, default=0.298,
                        help="Detector pixel scale in arcsec/pixel.")
    parser.add_argument("--wfe-budget", nargs="+", type=int,
                        default=build_wfe_budget([0, 100, 50, 36, 18, 9, 5]),
                        help="Flat WFE budget list in nm RMS per Zernike mode.")
    return parser.parse_args()


def main():
    args = parse_args()
    wavelengths_m = np.arange(args.wl_start, args.wl_stop + args.wl_step / 2, args.wl_step) * 1e-9

    for wavelength in wavelengths_m:
        psf_gen = PSF_Generator(
            optics_name="NewtonianTelescope",
            optics_version=args.optics_version,
            optics_primary_radius=args.primary_diameter / 2,
            optics_secondary_radius=args.secondary_diameter / 2,
            size_psf=args.size_psf,
            N_psfs=args.n_psfs,
            wfe_budget=args.wfe_budget,
            source=wavelength,
            chromatism="mono",
        )
        psf_gen.optical_system_initiator()
        psf_gen.obj.pixelscale = args.pixel_scale
        psf_gen.write_database_hdf5()
        print(f"Done: λ={wavelength*1e9:.0f} nm")


if __name__ == "__main__":
    main()
