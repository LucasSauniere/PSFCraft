

from psfcraft_draft.psf_tools import PSF_Generator
# from psfcraft.psf_tools_v2 import PSF_Generator
import ast # Makes it possible to convert string to list for wfe_budget

# Ask for parameters and get default values from PSF_Generator
# list_parameters = [obj.__defaults__[i] for i,obj in enumerate(PSF_Generator.__init__.__code__.co_varnames) if obj.__defaults__[i] is not None
# obj = PSF_Generator.__init__.__code__.co_varnames
list_parameters = list(PSF_Generator.__init__.__defaults__)
list_parameters.remove('mono') # Remove chromatism parameter 
inputs_parameters = ['Optics name', 
                    'Optics version', 
                    'Size of PSFs',
                    'Number of PSFs', 
                    'WFE Budget', 
                    'Source', 
                    'Filter',
                    'Sampling Wavelength']
units_parameters = ['', '', ' [pixels]', '',  ' [nm]', ' [nm]', '', ' [nm]']
inputs_parameters = [f'{param} (default is {default_value}{unit_param}) : ' if default_value is not None else f'{param} (default is None) : '
                     for param, default_value,unit_param in zip(inputs_parameters, list_parameters,units_parameters)]
# names_parameters = ['optics_name', 'optics_version', 'size_psf', 'N_psfs', 'wfe_budget', 'source', 'filter', 'sampling_wl']

def source_handling(source):
    ''' 
    Source can be : 
    - a float (monochromatic source)
    - a description of the spectrum (polychromatic source) TO BE IMPLEMENTED
    '''
    try : 
        return float(source)
    except ValueError:
        return source

def filter_handling(filter_option):
    '''
    
    '''
    try : 
        return float(filter_option)
    except ValueError:
        pass
    return filter_option

def sampling_handling(sampling_wl):
    '''
    
    '''
    try : 
        return float(sampling_wl)
    except ValueError:
        pass
    return sampling_wl

types_parameters = [str, str, int, float, ast.literal_eval, source_handling , filter_handling, sampling_handling]
# types_parameters = 4*[convert_value]+[ast.literal_eval]+[str]+2*[str,float]


def determine_chromatism(source_str):
    try:
        # Try to convert the string to a float
        float_value = float(source_str)
        # If successful, it's monochromatic
        return 'mono'
    except ValueError:
        # If conversion to float fails, it's polychromatic
        return 'poly'
    
print('\n\n')
print(20*'#'+"   "+"WELCOME TO PSF GENERATOR"+"   "+20*'#')
print('\n\n\n')
print('Please enter the parameters for the PSF Generator. Press enter to use the default value.\n')

for i in range(len(inputs_parameters)):
    inp = input(inputs_parameters[i])
    if inp!='' : 
        # We don't replace the default value if the user just presses enter
        list_parameters[i] = types_parameters[i](inp) 
        
    # print(names_parameters[i],type(convert_value(list_parameters[i])))
    if 'Source' in inputs_parameters[i]:
        chromatism = determine_chromatism(list_parameters[i])
        if chromatism == 'mono':
            # All parameters after source are not needed if source is a float because it means that the user wants to use monochromatic source
            break
print('\n')

print('Initiating PSF Generator with chosen parameters... ')

# print(names_parameters)
# print(list_parameters)
# print([type(e) for e in list_parameters])

# chromatism = determine_chromatism(list_parameters[5])

# Unpack parameters
optics_name, optics_version, size_psf, N_psfs, wfe_budget, source,filter_option, sampling_wl = list_parameters

# for e in list_parameters:
#     print(e,type(e))
# print([(e,type(e)) for e in list_parameters])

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
psf_generator.write_database_hdf5()