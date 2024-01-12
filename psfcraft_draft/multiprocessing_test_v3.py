import numpy as np 
import poppy

# from . import constants as cst
from euclidpsf import constants as cst

poppy.conf.use_multiprocessing = True
poppy.conf.use_fftw = False


class PSF_Euclid:

    """
    This class is used to generate a PSF for the Euclid telescope.
    The PSF is calculated using the POPPY package.
    The optical system is defined in the optical_system() method.
    The PSF is calculated using the compute_psf() method.
    The coefficients of the Zernike polynomials are defined in the coefs attribute.    
    """
    def __init__(self,fov_pixels=32):

        self.D1 = cst.DIAMETER_PRIMARY_MIRROR  # Diameter of the primary mirror
        self.D2 = cst.DIAMETER_SECONDARY_MIRROR  # Diameter of the secondary mirror
        self.r1 = self.D1 / 2
        self.r2 = self.D2 / 2
        self.pix_scale = cst.DETECTOR_PIXEL_SCALE  # Plate scale, 0.3 arcsec/pixel for NISP
        self.f = cst.TELESCOPE_FOCAL_LENGTH  # Effective focal length
        self.size = cst.DETECTOR_SIZE  # Size of the detector in pixels
        self.fov = fov_pixels * self.pix_scale/2  # Field of view in pixels
        # self.fov = 3 #field of view in arcsec
        self.coefs = np.zeros(100)

    def optical_compounds_v1(self,orientation='right'):
        '''
        Closest model, using that secondary area is 30% of primary area.
        Taking primary radius as 0.6m, then secondary radius is 0.199 m
        There is a doubt about the orientation of the secondary mirror. By default stars diffraction spikes are directed to the right with the angles attribute.
        '''
        angles = (15,135,255) if orientation=='left' else (360-15,360-135,360-255) 
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
                                                    support_angle=angles, # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    # support_offset_x=[0.009, 0.042, -0.012],
                                                    )
        return [first,second]    
    
    def optical_compounds_v1_2(self):
        '''
        Closest model, using that secondary area is 30% of primary area.
        Taking primary radius as 0.6m, then secondary radius is 0.199 m
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
                                                    support_angle=(15, 255, 135), # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    support_offset_x=[0.009, 0.042, -0.012],
                                                    )
        return [first,second]

    def optical_compounds_v2(self):
        '''
        Simple model using no offset for the secondary and three supports
        '''
        first = poppy.CircularAperture(radius=self.r1) # pupil radius in meters
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.r1, # secondary radius in meters
                                                    support_angle=(0, 240, 120), # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    )
        return [first,second]
    
    def optical_compounds_v3(self):
        '''
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=30e-2*self.r1,
                                                    support_angle=(10, 250, 130), # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    support_offset_x=[0.12, 0., -0.],
                                                    support_offset_y=[0., -0.12, 0.12],
                                                    )
        return [first,second]
    
    def optical_compounds_v4(self):
        '''
        Version corresponding to documentation proportions (LAM doc)
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=30e-2*self.r1,
                                                    support_angle=(15, 255, 135), # clockwise starting from top 
                                                    support_width=[0.03*0.6, 0.03*0.6, 0.03*0.6],
                                                    support_offset_x=[0.015*0.6, 0.07*0.6, -0.02*0.6],
                                                    )
        return [first,second]
    
    def optical_compounds_v5(self):
        '''
        Secondary radius is 11% of primary radius
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.r1,
                                                    # secondary_radius=0.3*u.m,
                                                    support_angle=(0, 240, 120), # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    support_offset_x=[-0.062, 0., 0.03],
                                                    support_offset_y=[-0.0, 0.063, -0.051],
                                                    )
        return [first,second]

    def compute_ocomp(self, osys_version="1", add_wfe=True):
        wfe = poppy.ZernikeWFE(radius=self.r1, coefficients=self.coefs)
        list_optical_compounds = getattr(self, "optical_compounds_v" + osys_version)()
        op_comp = poppy.CompoundAnalyticOptic(opticslist=list_optical_compounds + [wfe] if add_wfe else list_optical_compounds, name='Euclid Mirrors') # Combine into one optic
        self.op_comp = op_comp #save the optical compounds
        # return op_comp
         
    def compute_osys(self):
        osys = poppy.OpticalSystem()
        osys.add_pupil(self.op_comp)
        osys.add_detector(pixelscale=self.pix_scale, 
                        # fov_arcsec=9.6  # image plane coordinates in arcseconds
                        fov_arcsec= self.fov #
                        )
        self.osys = osys #save the optical system
        # return osys

    def compute_psf(self, wavelengths):
        """
        Computes PSF from current state of the object.
        """
        psf = self.osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
        self.psf = psf #save the psf
        # return psf

    def compute_psf_v2(self, wavelengths, osys_version="1", add_wfe=True):
        """
        Computes PSF from scratch recomputing each function.
        """
        ocomp = self.compute_ocomp(osys_version,add_wfe)
        osys = self.compute_osys(ocomp)
        psf = osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
        self.psf = psf #save the psf

    def reset_coefs(self): #reset the coefficients to zero
        self.coefs = np.zeros(110)



##################################################################################################################


from multiprocessing import Pool, cpu_count
import h5py

from tqdm import tqdm
import os 
# from psfcraft.optics import PSF_Euclid


import numpy as np 

def generate_coefficients(wfe_budget, sec_factor=1.0):
    """
    Generates a Numpy array of random coefficients for the Zernike polynomials following a uniform distribution.
    """
    return np.random.uniform(
        low=-1e-9 * np.array(wfe_budget) * sec_factor,
        high=1e-9 * np.array(wfe_budget) * sec_factor
    )

def generate_objects(size_psf, optics_version):
    """
    
    """
    obj = PSF_Euclid(fov_pixels=size_psf)
    # obj.reset_coefs() # Reset the coefficients to zero in case they were not
    obj.compute_ocomp( osys_version=optics_version , add_wfe=True )
    obj.compute_osys()
    return obj

def generate_objects_parallel(args):
    """
    The generate_objects_parallel function is a wrapper for generate_objects in case it has plural arguments.
    It allows it to be used with the multiprocessing.Pool.imap() method for parallel processing.
    """
    return generate_objects(*args)


def psf_computation( 
        obj,
        coefs_list, 
        source, 
        ):
    """
    This function computes the PSF for a given set of Zernike coefficients.
    It is used in the PSF_Generator class and now it computes the PSF from an existing class just by modifying the coefficients.
    """
    osys = obj.osys
    from astropy import units as u

    try :
        index_plane_wfe = [osys.planes[i].name=='Zernike WFE' for i in range(len(osys.planes))].index(True)
        osys.planes[index_plane_wfe].coefficients = coefs_list * u.m
    except :
        index_plane_wfe = [osys.planes[0].opticslist[i].name=='Zernike WFE' for i in range(len(osys.planes[0].opticslist))].index(True)
        osys.planes[0].opticslist[index_plane_wfe].coefficients = coefs_list * u.m
    
    # Using astropy units
    # plane_wfe = osys.planes[index_plane_wfe]
    # Need to convert list to Astropy Quantity with unit meters because the coefficients are in meters
    # osys.planes[index_plane_wfe].coefficients = coefs_list * u.m

    # # Using poppy ZernikeWFE module
    # from poppy import ZernikeWFE
    # osys.planes[index_plane_wfe] = ZernikeWFE(radius=obj.r1, coefficients=coefs_list)

    obj.osys = osys
    obj.compute_psf(source)
    psf = obj.psf[0].data
    return psf



def psf_computation_parallel(args):
    """
    The psf_computation_parallel function is a wrapper for psf_computation in case it has plural arguments.
    It allows it to be used with the multiprocessing.Pool.imap() method for parallel processing.
    """
    return psf_computation(*args)



from psfcraft_draft.utils import get_path_data

class PSF_Generator : 
    """
    This class is used to generate a database of PSFs.
    First we must set the parameters of the PSFs we want to generate.
    Then we can generate the PSFs and save them in a file.

    Parameters
    ----------
    optics_name : str
        Name of the optical system. By default, it is Euclid.
        Options : Euclid
    optics_version : str
        Version of the optical system. By default, it is v1. 
        The optical version is contained in psf_tools.py and might be updated.
    
    size_psf : int
        Size of the PSFs in pixels. The PSFs are square so only one parameter is needed.
    N_psfs : int
        Total number of PSFs to generate for the dataset.
    wfe_budget : list
        List of the WFE budget for each Zernike coefficient. 
        The coefficients are ordered according to Noll's indexation.
    
    source : float or list
        If source is a float, it is the wavelength of the monochromatic source in nanometers.
        If source is a list, it must be 'random_uniform' or 'random_normal'.
        In the first case, the source is a random spectral type with equal probability.
        In the second case, the source is a random spectral type with a normal distribution.

    filter : None, str or list
        Filter used for the PSFs. By default, it is None
        Options : None, 'VIS', 'Y', 'J', 'H', 'Ks', 'H+Ks', 'Y+J+H+Ks' or [bound_inf_bound_sup] in nm (to be implemented)

    sampling_wl : None, int or str
        Sampling wavelength for the spectra in nanometers. As the default source is monochromatic, sampling_wl is set to None.
        Could be set to "non-linear" to have a non-linear sampling of the spectra (could be useful for emission or absorption lines).

    """

    OPTICS_NAME_DEFAULT = 'Euclid'
    OPTICS_VERSION_DEFAULT = '1'

    SIZE_PSF = 32
    N_PSFS = int(1e3)
    WFE_BUDGET = [0, 100,100, 50,50,50]
    # WFE_BUDGET = [0, 100,100, 50,50,50, 35,35,35,35]

    SOURCE_DEFAULT = 2e-6
    CHROMATISM = 'mono'
    
    FILTER_DEFAULT = None
    SAMPLING_WL_DEFAULT = None


    def __init__(self, 
                optics_name = OPTICS_NAME_DEFAULT,
                optics_version = OPTICS_VERSION_DEFAULT,

                size_psf = SIZE_PSF,
                N_psfs = N_PSFS,
                wfe_budget = WFE_BUDGET,
                
                source = SOURCE_DEFAULT, 
                chromatism = CHROMATISM,

                filter = FILTER_DEFAULT, 
                sampling_wl = SAMPLING_WL_DEFAULT 
                
                ):

        self.optics_name = optics_name
        self.optics_version = optics_version

        self.path = get_path_data(self.optics_name)

        self.size_psf = int(size_psf)
        self.N_psfs = int(N_psfs)
        self.wfe_budget = wfe_budget # Should be given in nanometers
        self.N_orders = len(wfe_budget) # Number of Zernike coefficients but also the maximum order of Zernike polynomials in Noll's indexation.

        self.source = source
        self.filter = filter
        self.sampling_wl = sampling_wl # Should be given in nanometers

        self.chromatism = chromatism
        if self.chromatism == 'poly':
            self.sampling_wl = sampling_wl
        else : 
            self.source = float(self.source)


    def filename_builder(self,extension):
        """
        Builds the filename of the PSFs, containing all the parameters AND the extension.
        Should be called inside each method that writes a file.
        """
        # print(self.chromatism)
        # Name of the file containing the PSFs
        filename_psfs = None
        filename_psfs = self.optics_name + "_v" + self.optics_version # Name of the optical version and the optical system
        filename_psfs += "_N" + str(self.size_psf) # Size of the PSFs, by default 32x32 so N32
        filename_psfs += "_P"+format(self.N_psfs, '.0e').replace('+0','').replace('+','') # The number of PSFs is in a format "1e7" or "1e23" for example.
        filename_psfs += "_J" + str(self.N_orders) # Number of Zernike coefficients
        filename_psfs += "_ChP" if self.chromatism == 'poly' else '_ChM' # Chromatism of the source, either polychromatic or monochromatic
        
        if self.chromatism == 'poly':
            filename_psfs += "_Dw" + str(int(self.sampling_wl)) + "nm" # Sampling wavelength for spectra (in nm)
        else : 
            wavelength_format = str(int(self.source*1e9))
            # wavelength_format = format(float(self.source)*1e9, '.0e').replace('+0','').replace('+','')
            filename_psfs += "_W" + wavelength_format + "nm" # Wavelength of the monochromatic source (in nm)

        # Now we add the extension
        filename_psfs += extension
        self.filename_psfs = filename_psfs
    
        # return filename_psfs
        

    def existing_file(self):
        print("\n\n")
        self.filepath = os.path.join(self.path, self.filename_psfs)
        # If the file already exists, ask the user if they want to replace it
        if os.path.exists(self.filepath):
            print("File already exists.")
            remove = input("Do you want to remove it? (y/n) ").lower()
            while remove not in ["y","n"]:
                remove = input("Do you want to remove it? (y/n) ").lower()
            if remove == "y":
                os.remove(self.filepath)
                print("File removed.\n")
                return False
            else:
                print("File not removed.\n")
                return True
        return False
    


    def write_database_hdf5(self):
        self.file_extension = ".hdf5"
        self.filename_builder(self.file_extension)

        print("\nComputation started !")
        # print('Path data : ',self.path)
        print('Filename data : ',self.filename_psfs)

        if not(self.existing_file()):

            all_psfs = np.empty([self.N_psfs, self.size_psf, self.size_psf])
            all_weights = np.empty([self.N_psfs,self.N_orders])
            all_objects = np.empty((self.N_psfs), dtype=object)

            print("Computing the coefficients...")

            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(generate_coefficients, [self.wfe_budget]*self.N_psfs),total=self.N_psfs))

                all_weights[:] = results[:]

            print("Coefficients computed.\n\nComputing the objects...")

            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(generate_objects_parallel, [(self.size_psf,self.optics_version) for _ in range(self.N_psfs)]),total=self.N_psfs))

                all_objects[:] = results[:]

            print("Objects computed.\n\nComputing the PSFs...")
            
            obj = PSF_Euclid(fov_pixels=self.size_psf)
            obj.reset_coefs() # Reset the coefficients to zero in case they were not
            obj.compute_ocomp( osys_version=self.optics_version , add_wfe=True )
            obj.compute_osys()
            obj.compute_psf(self.source)
            psf_wo_aberration = obj.psf[0].data
            psf_wo_aberration = psf_wo_aberration.astype(np.float32)

            # print('type psf no aberration : ',type(psf_wo_aberration))
            
            items = [(all_objects[count],all_weights[count],self.source) for count in range(self.N_psfs)]
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap_unordered(psf_computation_parallel, items),total=self.N_psfs))

                all_psfs[:] = results[:]

            print("PSFs computed.")

            self.spectral_types = None # To implement
            
            # print('type psf no aberration : ',type(psf_wo_aberration))
            print("\nComputation finished !\nCreating the dataset...")
            # print("Saving the PSFs in ",self.filepath)

            with h5py.File(self.filepath, 'w') as hf:
                # Creating metadata group
                metadata_group = hf.create_group("METADATA")
                metadata_group.create_dataset('PSF_wo_aberration', data=psf_wo_aberration)

                metadata_group.create_dataset('size_psf', data=self.size_psf)
                metadata_group['size_psf'].attrs['unit'] = 'pixels'

                metadata_group.create_dataset('n_orders', data=self.N_orders)
                metadata_group['n_orders'].attrs['unit'] = 'Noll index'

                metadata_group.create_dataset('n_psfs', data=self.N_psfs)

                metadata_group.create_dataset('max_J', data=self.N_orders)
                metadata_group['max_J'].attrs['unit'] = 'Noll index'

                metadata_group.create_dataset('wfe_budget', data=self.wfe_budget)
                metadata_group['wfe_budget'].attrs['unit'] = 'nanometers'

                metadata_group.create_dataset('chromatism', data=self.chromatism)

                if self.chromatism == 'poly':
                    metadata_group.create_dataset('sampling_wl', data=self.sampling_wl)
                    metadata_group['sampling_wl'].attrs['unit'] = 'nanometers'

                    if isinstance(self.sampling_wl, list) and self.sampling_wl == 'non-linear':
                        metadata_group.create_dataset('wavelengths_source', data=self.source_wavelength)
                        metadata_group['wavelengths_source'].attrs['unit'] = 'nanometers'

                    metadata_group.create_dataset('spectral_types', data=self.spectral_types)

                else:
                    # Monochromatic source case
                    metadata_group.create_dataset('wavelength', data=self.source)
                    metadata_group['wavelength'].attrs['unit'] = 'nanometers'

                # Creating data group
                data_group = hf.create_group("DATA")
                data_group.create_dataset('all_psfs', data=all_psfs)
                data_group.create_dataset('all_weights', data=all_weights)

                if self.chromatism == 'poly':
                    # Creating unitary group
                    unitary_group = hf.create_group("UNITARY")
                    unitary_group.create_dataset('sampling_wl', data=self.sampling_wl)
                    unitary_group.create_dataset('spectral_types', data=self.spectral_types)

            print("\nDataset successfully saved !\n")
        else : 
            print("Can't write in the BDD, it already exists.")
            exit()




# if __name__ == '__main__':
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
    TODO : think of all the possible source we would use in this simulation.
    Then we would need to implement it in the PSF_Generator class.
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

def determine_chromatism(source_str):
    try:
        # Try to convert the string to a float
        float_value = float(source_str)
        # If successful, it's monochromatic
        return 'mono'
    except ValueError:
        # If conversion to float fails, it's polychromatic
        return 'poly'
    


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