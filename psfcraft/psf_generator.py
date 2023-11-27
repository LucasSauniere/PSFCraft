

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

types_parameters = [str, str, int, int, ast.literal_eval, str, str, float]
print('\n\n\n')
print(20*'#'+"   "+"WELCOME TO PSF GENERATOR"+"   "+20*'#')
print('\n\n\n')
for i in range(len(inputs_parameters)):
    inp = input(inputs_parameters[i])
    if inp!='' : 
        list_parameters[i] = types_parameters[i](inp) 
        # list_parameters[i] = types_parameters[i](inp) if types_parameters[i] != list else ast.literal_eval(inp)
    if names_parameters[i]=='source' and (type(ast.literal_eval(list_parameters[i]))==float or type(ast.literal_eval(list_parameters[i]))==int) :
        # All parameters after source are not needed if source is a float because it means that the user wants to use monochromatic source
        break
print('\n\n\n')

print('Initiating PSF Generator with chosen parameters... ')

# print(list_parameters)
# print([type(e) for e in list_parameters])

# # Instantiate PSF_Generator
# psf_generator = PSF_Generator(
#     optics_name=optics_name,
#     optics_version=optics_version,
#     size_psf=size_psf,
#     N_psfs=N_psfs,
#     wfe_budget=wfe_budget,
#     source=source,
#     filter=filter_option,
#     sampling_wl=sampling_wl
# )

# # Generate and save PSFs
# psf_generator.write_database_hdf()