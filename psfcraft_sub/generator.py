
class PSF_Generator:
    """
    PSF_Generator is a class that generates PSFs for a given optics.
    """
    def __init__(self,
                 ):
        
        self.name = name
        self.version = version

        self.primary_radius = primary_radius
        self.secondary_radius = secondary_radius

        self._EuclidPSF_basepath = '../data'

        self.pupil = None
        self.pupilopd = None  # This can optionally be set to a tuple indicating (filename, slice in datacube)

        self.pupil_radius = None  # Set when loading FITS file in _get_optical_system

        self.options = {}  # dict for storing other arbitrary options.

        # filter_list   available filter names in order by wavelength for public api
        # _filters      a dict of named tuples with name, filename, & default_nlambda with the filter name as the key
        self.filter_list, self._filters = self._get_filter_list()
        # choose a default filter, in case the user doesn't specify one
        self.filter = self.filter_list[0]

        self._rotation = None

        self._image_mask = None
        self.image_mask_list = []
        "List of available image_masks"

        self._pupil_mask = None
        self.pupil_mask_list = []
        "List of available pupil_masks"

        self.wfe_coefficients = None
        "List of WFE coefficients"


from psfcraft_sub.utils import PSF_Generator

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



if __name__=="__main__":

    print('\n\n'+20*'#'+"   "+"WELCOME TO PSF GENERATOR"+"   "+20*'#')
    print('\n\n\nPlease enter the parameters for the PSF Generator. Press enter to use the default value.\n')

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

    print('\nInitiating PSF Generator with chosen parameters... ')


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
    psf_generator.write_database_hdf5()