
import sys
from psf_tools import PSF_Generator

# Command-line arguments

optics_name = sys.argv[1]
optics_version = sys.argv[2]

size_psf = int(sys.argv[3])
N_psfs = int(sys.argv[8])
wfe_budget = list(map(float, sys.argv[4].split()))

source = sys.argv[5]

filter = sys.argv[6]
sampling_wl = sys.argv[7]

size_psf = 32
wfe_budget = [0, 100,100, 50,50,50, 36,36,36,36]
num_psfs = int(1e5)


source = 2e-6 # wavelength in nm, monochromatic
source = 'random_uniform' # all spectral types with equal probability




# gen = PSF_Generator(size_psf = size_psf, wfe_budget = wfe_budget, source = source, N_psfs = num_psfs)
# gen.write_database()

