############################## STELLAR TYPES PARAMETERS ##############################################
STELLAR_SPECTRAL_TYPES = ['O','B','A','F','G','K','M']
STELLAR_TEMPERATURES_MEAN = [40000,15000,8200,6600,5800,4300,3300] # In Kelvin
STELLAR_TEMPERATURES_STD = [i/20 for i in STELLAR_TEMPERATURES_MEAN] # In Kelvin
STELLAR_TEMPERATURES_BOUNDS = [[30000,50000],[10000,30000],[7500,10000],[6000,7500],[5200,6000],[3700,5200],[2400,3700]] # In Kelvin
STELLAR_EMISSION_LINES = ['Weak','Medium','Strong','Medium','Weak','Very Weak','Very Weak'] # Emission lines are defined as 'Strong', 'Medium', 'Weak' or Vey weak
STELLAR_AVERAGE_RADII = [16,7,3.5,2.1,1.2,0.8,0.4]
STELLAR_FRACTION_MAIN_SEQUENCE = [0.00003,0.13,0.6,3.,7.6,12.1,76.5] # From wikipedia (picture)
STELLAR_PARAMETERS_SIGMA = [] # Objective here would be to make the temperature and fraction vary by a term sigma (to be defined)
# Colors for plotting purposes
# STELLAR_COLORS = ['blue','cyan','green','yellow','orange','red','purple']
from matplotlib import pyplot as plt
STELLAR_COLORS = plt.cm.get_cmap('RdYlBu_r', 7)([0,1,2,3,4,5,6])

STELLAR_PARAMETERS = {
    'spectral_types': STELLAR_SPECTRAL_TYPES,
    'average_temperatures': STELLAR_TEMPERATURES_MEAN,
    'standarddeviation_temperatures': STELLAR_TEMPERATURES_STD,
    'temperature_bounds': STELLAR_TEMPERATURES_BOUNDS,
    'emission_lines': STELLAR_EMISSION_LINES,
    'average_radii': STELLAR_AVERAGE_RADII,
    'fraction_main_sequence': STELLAR_FRACTION_MAIN_SEQUENCE
}
