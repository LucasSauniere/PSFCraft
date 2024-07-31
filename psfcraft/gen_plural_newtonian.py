
from psfcraft.utils import PSF_Generator

OPTICS_NAME_DEFAULT = 'NewtonianTelescope'
OPTICS_VERSION_DEFAULT = '1_5'
OPTICS_PRIMARY_RADIUS = 0.5
OPTICS_SECONDARY_RADIUS = 0.1

SIZE_PSF = 32
N_PSFS = int(1e5)
WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9]
# WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9, 5,5,5,5,5,5,5]

# The default source size in meters.
SOURCE_DEFAULT = 6e-7
# The chromaticism of the PSF, either 'mono' for monochromatic or 
# 'poly' for polychromatic. Defaults to 'mono'.
CHROMATISM = 'mono'

# The default filter to use for the PSF. If None, no filter is applied.
FILTER_DEFAULT = None
# The default wavelength sampling, in meters. If None, uses the default 
# for the specified optics.
SAMPLING_WL_DEFAULT = None

if __name__=="__main__":
    step = 2e-7
    import numpy as np 
    
    for source in np.arange(2e-7,1.e-6+step,step):
        for version in ['1_'+str(i) for i in range(8)]:

            """Instantiate a PSFGenerator to generate PSFs.
          
            Args:
              optics_name (str): Name of the optics model to use.
              optics_version (str): Version of the optics model. 
              optics_primary_radius (float): Radius of the primary mirror.
              optics_secondary_radius (float): Radius of the secondary mirror.
            
              size_psf (int): Size of the generated PSF images in pixels.
              N_psfs (int): Number of PSFs to generate.
              wfe_budget (list): Wavefront error budget to use for PSF generation.
              
              source (float): Size of the astronomical source.
              chromatism (str): Whether PSF is monochromatic or polychromatic.
            
              filter (str): Filter to apply.
              sampling_wl (float): Wavelength sampling.
            
            Returns:
              psf_gen (PSF_Generator): An initialized PSFGenerator instance.
            """
            psf_gen = PSF_Generator(optics_name = OPTICS_NAME_DEFAULT,
                                    optics_version = version,
                                    optics_primary_radius = OPTICS_PRIMARY_RADIUS,
                                    optics_secondary_radius = OPTICS_SECONDARY_RADIUS,

                                    size_psf = SIZE_PSF,
                                    N_psfs = N_PSFS,
                                    wfe_budget = WFE_BUDGET,
                                    
                                    source = source, 
                                    chromatism = CHROMATISM,

                                    filter = FILTER_DEFAULT, 
                                    sampling_wl = SAMPLING_WL_DEFAULT 
                                    )
                        
            psf_gen.optical_system_initiator()
            psf_gen.write_database_hdf5()