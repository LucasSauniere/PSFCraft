
from psfcraft.utils import PSF_Generator

from psfcraft.constants import DIAMETER_PRIMARY_MIRROR,DIAMETER_SECONDARY_MIRROR

import numpy as np

OPTICS_NAME_DEFAULT = 'NewtonianTelescope'
OPTICS_VERSION_DEFAULT = '2'
# OPTICS_PRIMARY_RADIUS = 0.5
OPTICS_PRIMARY_RADIUS = DIAMETER_PRIMARY_MIRROR/2
# OPTICS_SECONDARY_RADIUS = 0.1
OPTICS_SECONDARY_RADIUS = DIAMETER_SECONDARY_MIRROR/2

SIZE_PSF = 32
N_PSFS = int(1e4)
WFE_BUDGET = [0, 100,100, 50,50,50]
# WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36]
# WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18]
# WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9]
# WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9, 5,5,5,5,5,5,5]

# The chromaticism of the PSF, either 'mono' for monochromatic or 
# 'poly' for polychromatic. Defaults to 'mono'.
CHROMATISM = 'mono'

# The default filter to use for the PSF. If None, no filter is applied.
FILTER_DEFAULT = None
# The default wavelength sampling, in meters. If None, uses the default 
# for the specified optics.
SAMPLING_WL_DEFAULT = None

DETECTOR_OVERSAMPLING = 2
FOV_ARCSEC = SIZE_PSF * 0.298  # Explicitly set FOV in arcseconds

step = 2e-7

# Sources given in micrometers but converted to meters.
sources_array = np.array( [
    1.5513, 1.6058, 1.6604, 1.7149, 1.7695, 1.824, 1.8786, 1.9332, 1.9877,
    1.1918, 1.2355, 1.2792, 1.3228, 1.3665, 1.4102, 1.4538, 1.4975, 1.5412,
    0.9653, 0.994, 1.0227, 1.0513, 1.08, 1.1087, 1.1373, 1.166, 1.1947
])* 1e-6
# sources_array = np.arange(2e-7,1.e-6+step,step)

if __name__=="__main__":
    
    import numpy as np 
    
    for source in sources_array:


        """Instantiate a PSFGenerator to generate PSFs.
      
        Args:
          optics_name (str): Name of the optics model to use.
          optics_version (str): Version of the optics model. 
          optics_primary_radius (float): Radius of the primary mirror.
          optics_secondary_radius (float): Radius of the secondary mirror.
        
          size_psf (int): Size of the generated PSF images in pixels.
          N_psfs (int): Number of PSFs to generate.
          wfe_budget (list): Wavefront error budget to use for PSF generation.
          
          source (int): Input wavelength .
          chromatism (str): Whether PSF is monochromatic or polychromatic.
        
          filter (str): Filter to apply.
          sampling_wl (float): Wavelength sampling.
        
        Returns:
          psf_gen (PSF_Generator): An initialized PSFGenerator instance.
        """
        psf_gen = PSF_Generator(optics_name = OPTICS_NAME_DEFAULT,
                                optics_version = OPTICS_VERSION_DEFAULT,
                                optics_primary_radius = OPTICS_PRIMARY_RADIUS,
                                optics_secondary_radius = OPTICS_SECONDARY_RADIUS,

                                size_psf = SIZE_PSF,
                                N_psfs = N_PSFS,
                                wfe_budget = WFE_BUDGET,
                                
                                source = source, 
                                chromatism = CHROMATISM,

                                filter = FILTER_DEFAULT, 
                                sampling_wl = SAMPLING_WL_DEFAULT,
                
                                detector_oversampling = DETECTOR_OVERSAMPLING, # Oversampling factor for the PSFs, default is 6
                                fov_arcsec = FOV_ARCSEC  # Explicitly set FOV
                                )
        psf_gen.optical_system_initiator()
        psf_gen.write_database_hdf5()

        # break