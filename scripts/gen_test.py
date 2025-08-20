
from psfcraft.utils import PSF_Generator
import numpy as np 

from psfcraft.utils import PSF_Generator, build_wfe_budget
from psfcraft.constants import DIAMETER_PRIMARY_MIRROR, DIAMETER_SECONDARY_MIRROR, DETECTOR_PIXEL_SCALE, STELLAR_TEMPERATURES_MEAN
import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='pysynphot')
warnings.filterwarnings('ignore', message='.*pkg_resources is deprecated.*')

import pysynphot as S

optics_name = 'NewtonianTelescope'
optics_version = '2'

primary_radius = DIAMETER_PRIMARY_MIRROR / 2
secondary_radius = DIAMETER_SECONDARY_MIRROR / 2

size_psf = 16
num_psfs = int(1e4)
# wfe_budget = [0, 100,100, 50,50,50]
wfe_budget = build_wfe_budget([0, 0, 50, 36, 18, 9])

# # The default source size in meters, for a monochromatic source.
# source = 6e-7
# # Optionally, you can use a black body source to simulate a star with a specific temperature.
# source = {'temperature': int(4e4), 'filter': 'Y', 'sampling': 5}  # Example for the Sun

detector_oversampling = 6
fov_arcsec = size_psf * DETECTOR_PIXEL_SCALE  # Explicitly set FOV in arcseconds
spectrum_sampling = 20

if __name__=="__main__":

    for temperature_star in STELLAR_TEMPERATURES_MEAN :

        source = {'temperature': temperature_star, 'filter': 'Y', 'sampling': spectrum_sampling} 

        psf_gen = PSF_Generator(optics_name = optics_name,
                                optics_version = optics_version,
                                optics_primary_radius = primary_radius,
                                optics_secondary_radius = secondary_radius,

                                size_psf = size_psf,
                                N_psfs = num_psfs,
                                wfe_budget = wfe_budget,
                                
                                source = source, 

                                detector_oversampling = detector_oversampling, # Oversampling factor for the PSFs, default is 6
                                fov_arcsec = fov_arcsec  # Explicitly set FOV
                                )
                    
        psf_gen.optical_system_initiator()
        psf_gen.write_database_hdf5()