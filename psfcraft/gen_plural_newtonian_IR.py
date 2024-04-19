
from psfcraft.utils import PSF_Generator

OPTICS_NAME_DEFAULT = 'NewtonianTelescope'
OPTICS_VERSION_DEFAULT = '1_5'
OPTICS_PRIMARY_DIAMETER = 1.2
OPTICS_PRIMARY_RADIUS = OPTICS_PRIMARY_DIAMETER/2
# Based on the following information :
# Secondary mirror area is 11% of primary mirror area, 
# which means that  
# A2 = 0.11*A1 = pi*(D1/2)^2 = 0.11*pi*(1.2/2)^2 = 0.11*0.18^2 = 0.0031 m^2
# Thus D2 = 2*sqrt(A2/pi) = 0.398 m
OPTICS_SECONDARY_DIAMETER = 0.398
OPTICS_SECONDARY_RADIUS = OPTICS_SECONDARY_DIAMETER / 2

SIZE_PSF = 32
N_PSFS = int(1e5)
WFE_BUDGET = [0, 100,100, 50,50,50, 36,36,36,36, 18,18,18,18,18, 9,9,9,9,9,9, 5,5,5,5,5,5,5]

# The chromaticism of the PSF, either 'mono' for monochromatic or 
# 'poly' for polychromatic. Defaults to 'mono'.
CHROMATISM = 'mono'

# The default filter to use for the PSF. If None, no filter is applied.
FILTER_DEFAULT = None
# The default wavelength sampling, in meters. If None, uses the default 
# for the specified optics.
SAMPLING_WL_DEFAULT = None

if __name__=="__main__":
    
    import numpy as np 
    from psfcraft.constants import GRISM_BGS_CUTS,GRISM_RGS_CUTS
    
    for bounds in [GRISM_BGS_CUTS,GRISM_RGS_CUTS]:
        for source in np.linspace(bounds[0]*1e-9,bounds[1]*1e-9,5):
            version = "1"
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
            psf_gen.obj.pixelscale = 0.298 # Euclid Pixel scale
            psf_gen.write_database_hdf5()