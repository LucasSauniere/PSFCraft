
import numpy as np 

from psfcraft.utils import PSF_Generator
from psfcraft.constants import DIAMETER_PRIMARY_MIRROR, DIAMETER_SECONDARY_MIRROR

optics_name = 'NewtonianTelescope'
optics_version = '2'

primary_radius = DIAMETER_PRIMARY_MIRROR / 2
secondary_radius = DIAMETER_SECONDARY_MIRROR / 2

size_psf = 16
num_psfs = int(1e2)

from psfcraft.utils import build_wfe_budget

wfe_budget = build_wfe_budget([0, 0, 50, 36])
# WFE_BUDGET = build_wfe_budget([0, 0, 50, 36, 18, 9])

# The chromaticism of the PSF, either 'mono' for monochromatic or 
# 'poly' for polychromatic. Defaults to 'mono'.
chromatism = 'poly'

# The default filter to use for the PSF. If None, no filter is applied.
filter_name = None
# The default wavelength sampling, in meters. If None, uses the default 
# for the specified optics.
sampling_wl = None

from psfcraft.constants import FILTER_Y_CUTS
import pysynphot as S
import warnings
warnings.filterwarnings('ignore', category=UserWarning, module='pysynphot')

temperature_star = 1e4
bb = S.BlackBody(temperature_star)

if __name__=="__main__":
  for bounds in [FILTER_Y_CUTS]:
    wavelengths = np.linspace(bounds[0],bounds[1],5)*10
    source = {'wavelengths': wavelengths*1e-10, 'weights' : bb(wavelengths)} # bb requires wavelengths in Angstroms

    psf_gen = PSF_Generator(optics_name = optics_name,
                            optics_version = optics_version,
                            optics_primary_radius = primary_radius,
                            optics_secondary_radius = secondary_radius,

                            size_psf = size_psf,
                            N_psfs = num_psfs,
                            wfe_budget = wfe_budget,
                            
                            source = source, 
                            chromatism = chromatism,

                            filter = filter_name, 
                            sampling_wl = sampling_wl 
                            )
    psf_gen.optical_system_initiator()
    psf_gen.obj.pixelscale = 0.298 # Euclid Pixel scale
    psf_gen.write_database_hdf5()