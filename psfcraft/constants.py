
from astropy import units as u

filter_Y_cuts = [950, 1212] #nm
filter_J_cuts = [1168, 1567] #nm
filter_H_cuts = [1522, 2021] #nm

grism_bgs_cuts = [920,1250] #nm
grism_rgs_cuts = [1250,1850] #nm

# Telescope parameters
telescope_focal_length = 24.5 # meters
telescope_diameter_1 = 1.2 # meters
telescope_diameter_2 = 0.398 # meters
f_number = telescope_focal_length/telescope_diameter_1

# Detector parameters
detector_size = 2048 # pixels
detector_pixel_size = 18 # microns
detector_pixel_scale = 0.3 # arcsec/pixel


spectral_types = ['O','B','A','F','G','K','M']
average_temperatures = [40000,15000,8200,6600,5800,4300,3300] # In Kelvin
average_radii = [16,7,3.5,2.1,1.2,0.8,0.4]
fraction_main_sequence = [0.00003,0.12,0.61,3.,7.6,12.,76.] # From wikipedia