
from astropy import units as u

# General parameters
# Could fill this with a config file or with another python package 

# Telescope optical parameters
TELESCOPE_FOCAL_LENGTH = 24.5 # meters
DIAMETER_PRIMARY_MIRROR = 1.2 # meters
# Based on the following information :
# Secondary mirror area is 11% of primary mirror area, 
# which means that  
# A2 = 0.11*A1 = pi*(D1/2)^2 = 0.11*pi*(1.2/2)^2 = 0.11*0.18^2 = 0.0031 m^2
# Thus D2 = 2*sqrt(A2/pi) = 0.398 m
DIAMETER_SECONDARY_MIRROR = 0.398 # meters
f_number = TELESCOPE_FOCAL_LENGTH/DIAMETER_PRIMARY_MIRROR

# NISP optical parameters
FILTER_Y_CUTS = [950, 1212] #nm
FILTER_J_CUTS = [1168, 1567] #nm
FILTER_H_CUTS = [1522, 2021] #nm

GRISM_BGS_CUTS_WO = [880,1366] #nm, FWHM without dichroic
GRISM_BGS_CUTS = [926,1366] #nm, FWHM with dichroic
GRISM_RGS_CUTS = [1206,1892] #nm

# Detector parameters : 
DETECTOR_SIZE = 2048 # pixels
# subject to temperature on flight
DETECTOR_PIXEL_SIZE = 17.98 # microns
DETECTOR_PIXEL_SCALE = 0.298 # arcsec/pixel

# Stellar parameters
STELLAR_SPECTRAL_TYPES = ['O','B','A','F','G','K','M']
STELLAR_AVERAGE_TEMPERATURES = [40000,15000,8200,6600,5800,4300,3300] # In Kelvin
STELLAR_AVERAGE_RADII = [16,7,3.5,2.1,1.2,0.8,0.4]
STELLAR_FRACTION_MAIN_SEQUENCE = [0.00003,0.13,0.61,3.,7.6,12.,76.] # From wikipedia