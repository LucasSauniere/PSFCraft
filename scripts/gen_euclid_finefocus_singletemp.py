
from psfcraft.utils import PSF_Generator
import numpy as np 
import sys 

from psfcraft.utils import PSF_Generator, build_wfe_budget
from psfcraft.constants import DIAMETER_PRIMARY_MIRROR, DIAMETER_SECONDARY_MIRROR, DETECTOR_PIXEL_SCALE, STELLAR_TEMPERATURES_MEAN

optics_name = 'NewtonianTelescope'
optics_version = '2'

primary_radius = DIAMETER_PRIMARY_MIRROR / 2
secondary_radius = DIAMETER_SECONDARY_MIRROR / 2

size_psf = 16
num_psfs = int(1e4)
# wfe_budget = [0, 100,100, 50,50,50]
# wfe_budget = build_wfe_budget([0, 100, 50, 36, 18, 9])
# wfe_budget = build_wfe_budget([0, 100, 500, 360, 180])
wfe_budget = [0,1000,1000,\
                100,36,36,\
                    20,20,20,20]
# wfe_budget = build_wfe_budget([0, 100, 50, 36])
# wfe_budget = [0,1000,1000,\
#                 500,100,100,\
#                     50,50,50,50]

detector_oversampling = 6
fov_arcsec = size_psf * DETECTOR_PIXEL_SCALE  # Explicitly set FOV in arcseconds
spectrum_sampling = 11

if __name__=="__main__":

    # Parse command-line argument for temperature index
    if len(sys.argv) < 2:
        print("Usage: python gen_euclid_finefocus_singletemp.py <temperature_index>")
        print(f"Available indices: 0 to {len(STELLAR_TEMPERATURES_MEAN) - 1}")
        print(f"Available temperatures: {STELLAR_TEMPERATURES_MEAN}")
        sys.exit(1)
    
    try:
        temp_index = int(sys.argv[1])
    except ValueError:
        print("Error: Temperature index must be an integer")
        sys.exit(1)
    
    if temp_index < 0 or temp_index >= len(STELLAR_TEMPERATURES_MEAN):
        print(f"Error: Temperature index must be between 0 and {len(STELLAR_TEMPERATURES_MEAN) - 1}")
        print(f"Available temperatures: {STELLAR_TEMPERATURES_MEAN}")
        sys.exit(1)
    
    # Get the temperature for the specified index
    temperature_star = STELLAR_TEMPERATURES_MEAN[temp_index]
    print(f"Generating PSF database for temperature index {temp_index}: {temperature_star} K")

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