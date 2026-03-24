"""Generate monochromatic PSF databases for a sweep of wavelengths and aperture versions.

Sweeps wavelengths from 200 nm to 1 µm in steps of 200 nm and generates one
HDF5 database per (wavelength, aperture version) combination.

Usage
-----
    python scripts/gen_newtonian_monochromatic.py
    python scripts/gen_newtonian_monochromatic.py --versions 1_3 1_5 --n-psfs 50000
    python scripts/gen_newtonian_monochromatic.py --wl-start 4e-7 --wl-stop 1e-6 --wl-step 2e-7

Output
------
    $PSFCRAFT_DATA_DIR/PSFCraft/NewtonianTelescope/v<version>/<filename>.hdf5
    One file per (wavelength, version) pair.
"""
import argparse
import numpy as np

from psfcraft.utils import PSF_Generator, build_wfe_budget


def parse_args():
    parser = argparse.ArgumentParser(
        description="Monochromatic PSF sweep over wavelengths and aperture versions.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--versions", nargs="+",
                        default=[f"1_{i}" for i in range(8)],
                        help="List of aperture versions to generate (e.g. 1_3 1_5).")
    parser.add_argument("--primary-radius", type=float, default=0.5,
                        help="Primary mirror radius in metres.")
    parser.add_argument("--secondary-radius", type=float, default=0.1,
                        help="Secondary mirror radius in metres.")
    parser.add_argument("--size-psf", type=int, default=32,
                        help="PSF image size in pixels.")
    parser.add_argument("--n-psfs", type=int, default=100_000,
                        help="Number of PSFs per database.")
    parser.add_argument("--wl-start", type=float, default=2e-7,
                        help="Start wavelength in metres.")
    parser.add_argument("--wl-stop", type=float, default=1e-6,
                        help="Stop wavelength in metres (inclusive).")
    parser.add_argument("--wl-step", type=float, default=2e-7,
                        help="Wavelength step in metres.")
    parser.add_argument("--wfe-budget", nargs="+", type=int,
                        default=build_wfe_budget([0, 100, 50, 36, 18, 9]),
                        help="Flat WFE budget list in nm RMS per Zernike mode.")
    return parser.parse_args()


def main():
    args = parse_args()
    wavelengths = np.arange(args.wl_start, args.wl_stop + args.wl_step / 2, args.wl_step)

    for wavelength in wavelengths:
        for version in args.versions:
            psf_gen = PSF_Generator(
                optics_name="NewtonianTelescope",
                optics_version=version,
                optics_primary_radius=args.primary_radius,
                optics_secondary_radius=args.secondary_radius,
                size_psf=args.size_psf,
                N_psfs=args.n_psfs,
                wfe_budget=args.wfe_budget,
                source=wavelength,
                chromatism="mono",
            )
            psf_gen.optical_system_initiator()
            psf_gen.write_database_hdf5()
            print(f"Done: version={version}  λ={wavelength*1e9:.0f} nm")


if __name__ == "__main__":
    main()
