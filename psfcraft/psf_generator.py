

from psf_tools import PSF_Generator
import ast # Makes it possible to convert string to list for wfe_budget

# Ask for parameters
list_parameters = ['Euclid', '1', 32, 1e2, [0, 100,100, 50,50,50], 2e-6, None, None]
inputs_parameters = ['Optics name ', 
                    'Optics version ', 
                    'Size of PSFs ',
                    'Number of PSFs ', 
                    'WFE Budget ', 
                    'Source ', 
                    'Filter ',
                    'Sampling Wavelength ']
inputs_parameters = [f'{param}(default is {default_value}) : ' if default_value is not None else f'{param} (default is None) : '
                     for param, default_value in zip(inputs_parameters, list_parameters)]

names_parameters = ['optics_name', 'optics_version', 'size_psf', 'N_psfs', 'wfe_budget', 'source', 'filter', 'sampling_wl']

def convert_value(value_str):
    # Try to convert to int
    try:
        return int(value_str)
    except ValueError:
        pass

    # Try to convert to float
    try:
        return float(value_str)
    except ValueError:
        pass

    # Try to use ast.literal_eval for other types
    try:
        return ast.literal_eval(value_str)
    except (SyntaxError, ValueError):
        pass

    # If all conversion attempts fail, return the original string
    return value_str


# types_parameters = [str, str, int, int, ast.literal_eval, str, str, float]
types_parameters = [convert_value for _ in range(len(inputs_parameters))]

print('\n\n\n')
print(20*'#'+"   "+"WELCOME TO PSF GENERATOR"+"   "+20*'#')
print('\n\n\n')
for i in range(len(inputs_parameters)):
    inp = input(inputs_parameters[i])
    if inp!='' : 
        list_parameters[i] = types_parameters[i](inp) 
        # list_parameters[i] = types_parameters[i](inp) if types_parameters[i] != list else ast.literal_eval(inp)
    if names_parameters[i]=='source' and (type(convert_value(inp))==float or type(convert_value(inp))==int) :
        # All parameters after source are not needed if source is a float because it means that the user wants to use monochromatic source
        chromatism = 'mono'
        break
    else :
        chromatism = 'poly'
print('\n\n\n')

print('Initiating PSF Generator with chosen parameters... \n')

print(list_parameters)
print([type(e) for e in list_parameters])

# Unpack parameters
optics_name, optics_version, size_psf, N_psfs, wfe_budget, source,filter_option, sampling_wl = list_parameters

# Instantiate PSF_Generator
psf_generator = PSF_Generator(
    optics_name=optics_name,
    optics_version=optics_version,
    size_psf=size_psf,
    N_psfs=N_psfs,
    wfe_budget=wfe_budget,
    source=source,
    chromatism = chromatism,
    filter=filter_option,
    sampling_wl=sampling_wl
)

# Generate and save PSFs
psf_generator.write_database_hdf()

