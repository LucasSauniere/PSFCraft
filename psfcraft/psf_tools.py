
import numpy as np 
import os 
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
        self.coefs = np.zeros(20)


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
    
    

    def compute_ocomp(self, osys_version="v1", add_wfe=True):
        wfe = poppy.ZernikeWFE(radius=self.r1, coefficients=self.coefs)
        list_optical_compounds = getattr(self, "optical_compounds_" + osys_version)()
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




def generate_coefficients(wfe_budget, sec_factor=1.0):
    """
    Generates a list of random coefficients for the Zernike polynomials following a uniform distribution and limited by the WFE budget.
    WFE budget is a list coefficients in nm for each Zernike polynomial following the Noll's index convention.
    The sec_factor is used to scale the coefficients to a "security" factor.
    The output is a list of coefficients in meters.
    """
    coefficients = []
    for term in wfe_budget:
        coefficients.append(
                            # convert nm to meters, get value in range
                            np.random.uniform(low=-1e-9 * term * sec_factor, high=1e-9 * term * sec_factor)
                            )
    return coefficients



from multiprocessing import Pool, cpu_count
import h5py

from tqdm import tqdm

def psf_computation( size_psf , coefs_list, source, optics_version ):
    """
    This function computes the PSF for a given set of Zernike coefficients.
    It is used in the PSF_Generator class.
    """
    obj = PSF_Euclid(fov_pixels=size_psf)
    max_J = len(coefs_list)
    # obj.size = size_psf
    obj.coefs[:max_J] = coefs_list
    obj.compute_ocomp( osys_version=optics_version , add_wfe=True )
    obj.compute_osys()
    obj.compute_psf(source)
    psf = obj.psf[0].data
    coefficients = obj.coefs[:max_J]
    return coefficients,psf

def psf_computation_parallel(args):
    """
    The psf_computation_parallel function is a wrapper for psf_computation.
    It allows it to be used with the multiprocessing.Pool.imap() method for parallel processing.
    """
    return psf_computation(*args)

from psfcraft.utils import path_data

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
    OPTICS_VERSION_DEFAULT = 'v1'

    SOURCE_DEFAULT = 2e-6
    FILTER_DEFAULT = None
    SAMPLING_WL_DEFAULT = None

    CHROMATISM = 'mono'

    def __init__(self, 
                optics_name = OPTICS_NAME_DEFAULT,
                optics_version = OPTICS_VERSION_DEFAULT,

                size_psf = 32,
                N_psfs = 1e2,
                wfe_budget = [0, 100,100, 50,50,50],
                
                source = SOURCE_DEFAULT, 
                chromatism = CHROMATISM,

                filter = FILTER_DEFAULT, 
                sampling_wl = SAMPLING_WL_DEFAULT 
                
                ):

        self.path = path_data

        self.optics_name = optics_name
        self.optics_version = optics_version

        self.size_psf = size_psf
        self.N_psfs = N_psfs
        self.wfe_budget = wfe_budget # Should be given in nanometers
        self.N_orders = len(wfe_budget) # Number of Zernike coefficients but also the maximum order of Zernike polynomials in Noll's indexation.

        self.source = source
        self.filter = filter
        self.sampling_wl = sampling_wl # Should be given in nanometers

        self.chromatism = chromatism
        if self.chromatism == 'poly':
            self.sampling_wl = sampling_wl
            
        # print(self.chromatism)
        # Name of the file containing the PSFs
        self.filename_psfs = None
        self.filename_psfs = "PSFs_" + self.optics_version # Name of the optical version, by default Euclid
        self.filename_psfs +=  "N" + str(self.size_psf) # Size of the PSFs, by default 32x32 so N32
        self.filename_psfs += "_P"+format(self.N_psfs, '.0e').replace('+0','').replace('+','') # The number of PSFs is in a format "1e7" or "1e23" for example.
        self.filename_psfs += "_J" + str(self.N_orders) # Number of Zernike coefficients
        self.filename_psfs += "_ChP" if self.chromatism == 'poly' else '_ChM' # Chromatism of the source, either polychromatic or monochromatic
        
        if self.chromatism == 'poly':
            self.filename_psfs += "_Dw" + str(int(self.sampling_wl)) + "nm" # Sampling wavelength for spectra (in nm)


    def existing_file(self):
        print("\n\n")
        # If the file already exists, ask the user if they want to replace it
        if self.filename_psfs in os.listdir(self.path):
            print("File already exists.")
            remove = input("Do you want to remove it? (y/n) ").lower()
            if remove == "y":
                os.remove(self.filepath)
                print("File removed")
                return False
            else:
                print("File not removed.")
                return True
        return False
    
    # def write_database_npz(self):
    #     """
    #     This method writes the PSFs in a npz file.
    #     """
    #     if not(self.existing_file()):
    #         all_psfs = np.zeros([self.N_psfs, self.size_psf, self.size_psf])
    #         all_weights = np.zeros([self.N_psfs,self.max_J])

    #         items = [(self.size_psf,generate_coefficients(self.wfe_budget, sec_factor=1.0),self.source) for _ in range(self.N_psfs)]
    #         with Pool(cpu_count()-1) as pool :
    #             results = list(tqdm(pool.imap(psf_computation_parallel, items),total=self.N_psfs))

    #             for i,result in enumerate(results):
    #                 all_weights[i] , all_psfs[i] = result

    #         full_filename_psfs = os.path.join(path_data,self.filename_psfs+".npz")

    #         print("Computation finished !")
    #         print("Saving the PSFs in ",full_filename_psfs)
    #         np.savez(full_filename_psfs, psfs=all_psfs, weights=all_weights)
    #         print("PSFs saved !")


    def write_database_hdf(self):
        if not(self.existing_file()):
            all_psfs = np.zeros([self.N_psfs, self.size_psf, self.size_psf])
            all_weights = np.zeros([self.N_psfs,self.max_J])

            items = [(self.size_psf,generate_coefficients(self.wfe_budget, sec_factor=1.0),self.source) for _ in range(self.N_psfs)]
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(psf_computation_parallel, items),total=self.N_psfs))

                for i,result in enumerate(results):
                    all_weights[i] , all_psfs[i] = result

            full_filename_psfs = os.path.join(path_data,self.filename_psfs+ ".hdf5")

            self.spectral_types = None # To implement

            psf_wo_aberration = psf_computation( self.size_psf , [0], self.source, self.optics_version )
            # Need to save this psf_wo_aberration in the hdf file
            print("Computation finished !")
            print("Saving the PSFs in ",full_filename_psfs)

            with h5py.File(full_filename_psfs, 'w') as hf:
                # Creating metadata group
                metadata_group = hf.create_group("METADATA")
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
                
            print("Computation finished!")
            print("Saving the PSFs in", full_filename_psfs)


                # # Creating groups and datasets
                # # Creating metadata group
                # metadata_group = hf.create_group("METADATA")
                # metadata_group.create_dataset('PSF_attributes', data=None)

                # metadata_group['size_psf'].attrs['unit'] = 'pixels'
                # metadata_group['n_orders'].attrs['unit'] = 'Noll index'

                # metadata_group.create_dataset('size_psf', data=self.size_psf)
                # metadata_group['size_psf'].attrs['unit'] = 'pixels'

                # metadata_group.create_dataset('n_orders', data=self.n_orders)
                # metadata_group['n_orders'].attrs['unit'] = 'Noll index'

                # metadata_group.create_dataset('n_psfs', data=self.n_psfs)
                
                # metadata_group.create_dataset('max_J', data=self.max_J)
                # metadata_group['max_J'].attrs['unit'] = 'Noll index'

                # metadata_group.create_dataset('n_weights', data=self.n_weights)
                # metadata_group['n_weights'].attrs['unit'] = 'Noll index'
                # metadata_group.create_dataset('wfe_budget', data=self.n_weights)

                # if self.chromatism == 'poly':
                #     metadata_group.create_dataset('sampling_wl', data=self.sampling_wl)
                #     # If the sampling is non-linear, we save the wavelengths of the source
                #     if type(self.sampling_wl)=='non-linear':
                #         metadata_group.create_dataset('wavelengths_source', data=self.source_wavelength)
                #     metadata_group.create_dataset('spectral_types', data=self.spectral_types)

                # else : 
                #     metadata_group.create_dataset('wavelength', data=self.source_wavelength)

                # # Creating data group
                # data_group = hf.create_group("DATA")
                # data_group.create_dataset('all_psfs', shape=all_psfs.shape,data=all_psfs)
                # data_group.create_dataset('all_weights', shape=all_weights.shape,data=all_weights)

                # # Creating unitary group that contains all the information concerning each PSF
                # unitary_group = hf.create_group("UNITARY")
                

                # if self.chromatism == 'poly':
                #     unitary_group.create_dataset('sampling_wl', data=self.sampling_wl)
                #     unitary_group.create_dataset('spectral_types', data=self.spectral_types)



            # # Creating dimension
            # dim_J = ncfile.createDimension('n_orders', n_orders )     # number of orders of Zernike polynomials (given as j Noll index)
            # dim_psfs = ncfile.createDimension('n_psfs', n_psfs)    # number of psfs for polyorder
            # dim_maxJ = ncfile.createDimension('max_J', max_J )     # number of orders of Zernike polynomials (given as j Noll index)
            # dim_weights = ncfile.createDimension('n_weights', n_weights)    # longitude axis
            # dim_pic = ncfile.createDimension('size_pic', self.size_psf) # size of the picture
            # dim_none = ncfile.createDimension('dim_none', None) # unlimited axis (can be appended to).

            # # ncfile.title = 'PSF_DBW_test'
            # ncfile.institution = 'CPPM'
            # ncfile.source = 'Python'
            # ncfile.computer = 'Poppy'
            # ncfile.min_J = str(mini_J)
            # ncfile.max_J = str(max_J)
            # ncfile.budget = str(wfe_budget)
     

        else : 
            print("Can't write in the BDD, it already exists.")
            exit()













