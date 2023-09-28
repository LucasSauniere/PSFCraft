
from astropy import units as u

filter_Y_cuts = [950, 1212]
filter_J_cuts = [1168, 1567]
filter_H_cuts = [1522, 2021]

grism_bgs_cuts = [920,1250]
grism_rgs_cuts = [1250,1850]


spectral_types = ['O','B','A','F','G','K','M']
average_temperatures = [40000,15000,8200,6600,5800,4300,3300]
average_radii = [16,7,3.5,2.1,1.2,0.8,0.4]
fraction_main_sequence = [0.00003,0.12,0.61,3.,7.6,12.,76.] # From wikipedia