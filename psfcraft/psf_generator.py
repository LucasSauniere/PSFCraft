


from psf_tools import PSF_Euclid , generate_coefficients
from utils import path_data
import numpy as np ; import os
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


class PSF_Generator : 
    """
    This class is used to generate a database of PSFs.
    First we must set the parameters of the PSFs we want to generate.
    Then we can generate the PSFs and save them in a file.

    Parameters
    ----------
    optics_name : str
        Name of the optical system. By default, it is Euclid.
    optics_version : str
        Version of the optical system. By default, it is v1. 
        The optical version is contained in psf_tools.py and might be updated.
    
    size_psf : int
        Size of the PSFs in pixels. The PSFs are square so only one parameter is needed.
    wfe_budget : list
        List of the WFE budget for each Zernike coefficient. 
        The coefficients are ordered according to Noll's indexation.
    
    source : float or list
        If source is a float, it is the wavelength of the monochromatic source in nanometers.
        If source is a list, it must be 'random_uniform' or 'random_normal'.
        In the first case, the source is a random spectral type with equal probability.
        In the second case, the source is a random spectral type with a normal distribution.
    N_psfs : int
        Total number of PSFs to generate for the dataset.
    sampling_wl : int
        Sampling wavelength for the spectra in nanometers. If None, the source is monochromatic.

    """
    def __init__(self, 
                optics_name = 'Euclid',
                optics_version = 'v1',

                size_psf = 32,
                wfe_budget = [0, 100,100, 50,50,50],
                
                source = 2e-6, # 

                filter = 'Y',
                # source = 'random_uniform', # all spectral types with equal probability

                N_psfs = 1e6,
                sampling_wl=None
                
                
                ):

        # self.obj = PSF_Euclid()
        self.path = path_data
        self.optics_name = optics_name
        self.optical_version = optics_version


        self.wfe_budget = wfe_budget # Should be given in nanometers
        self.size_psf = size_psf
        self.N_orders = len(wfe_budget) # Number of Zernike coefficients but also the maximum order of Zernike polynomials in Noll's indexation.
        self.source = source
        self.N_psfs = N_psfs
        self.sampling_wl = sampling_wl # Should be given in nanometers

        if type(self.source) == list:
            self.chromatism = 'poly'
        else : 
            self.chromatism = 'mono'
            self.source_wavelength = source
 
        # Name of the file containing the PSFs
        self.filename_psfs = None
        self.filename_psfs = "PSFs_" + self.optical_version # Name of the optical version, by default Euclid
        self.filename_psfs +=  "N" + str(self.size_psf) # Size of the PSFs, by default 32x32 so N32
        self.filename_psfs += "_P"+format(self.N_psfs, '.0e').replace('+0','').replace('+','') # The number of PSFs is in a format "1e7" or "1e23" for example.
        self.filename_psfs += "_J" + str(self.N_orders) # Number of Zernike coefficients
        self.filename_psfs += "_ChP" if self.chromatism == 'poly' else '_ChM' # Chromatism of the source, either polychromatic or monochromatic
        self.filename_psfs += "_Dw" + str(int(self.sampling_wl)) + "nm" if self.chromatism == 'poly' else "" # Sampling wavelength for spectra (in nm)


    def existing_file(self):
        res = False
        print("\n\n")
        # If the file already exists, we ask the user if he wants to replace it
        if self.filename_psfs in os.listdir(self.path):
            print("BDD already exists")
            remove = input("Do you want to remove it ? (y/n) ")
            if remove == "y":
                os.remove(self.filepath)
                print("BDD removed")
                # res = False
            else:
                print("BDD not removed.")
                res = True
        return res
    
    def write_database_npz(self):
        """
        This method writes the PSFs in a npz file.
        """
        if not(self.existing_file()):
            all_psfs = np.zeros([self.N_psfs, self.size_psf, self.size_psf])
            all_weights = np.zeros([self.N_psfs,self.max_J])

            items = [(self.size_psf,generate_coefficients(self.wfe_budget, sec_factor=1.0),self.source) for _ in range(self.N_psfs)]
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(psf_computation_parallel, items),total=self.N_psfs))

                for i,result in enumerate(results):
                    all_weights[i] , all_psfs[i] = result

            full_filename_psfs = os.path.join(path_data,self.filename_psfs+".npz")

            print("Computation finished !")
            print("Saving the PSFs in ",full_filename_psfs)
            np.savez(full_filename_psfs, psfs=all_psfs, weights=all_weights)
            print("PSFs saved !")


    def write_database_hdf(self):
        if not(self.existing_file()):
            all_psfs = np.zeros([self.N_psfs, self.size_psf, self.size_psf])
            all_weights = np.zeros([self.N_psfs,self.max_J])

            items = [(self.size_psf,generate_coefficients(self.wfe_budget, sec_factor=1.0),self.source) for _ in range(self.N_psfs)]
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(psf_computation_parallel, items),total=self.N_psfs))

                for i,result in enumerate(results):
                    all_weights[i] , all_psfs[i] = result

            full_filename_psfs = os.path.join(path_data,self.filename_psfs+".npz")

            self.spectral_types = None # To implement

            print("Computation finished !")
            print("Saving the PSFs in ",full_filename_psfs)

            with h5py.File(full_filename_psfs, 'w') as hf:
                # Creating groups and datasets
                # Creating metadata group
                metadata_group = hf.create_group("METADATA")
                metadata_group.create_dataset('size_psf', data=self.size_psf)
                metadata_group.create_dataset('n_orders', data=self.n_orders)
                metadata_group.create_dataset('n_psfs', data=self.n_psfs)
                metadata_group.create_dataset('max_J', data=self.max_J)
                metadata_group.create_dataset('n_weights', data=self.n_weights)
                metadata_group.create_dataset('wfe_budget', data=self.n_weights)

                if self.chromatism == 'poly':
                    metadata_group.create_dataset('sampling_wl', data=self.sampling_wl)
                else : 
                    metadata_group.create_dataset('wavelength', data=self.source_wavelength)

                # Creating data group
                psfs_group = hf.create_group("PSFS")
                psfs_group.create_dataset('all_psfs', shape=all_psfs.shape,data=all_psfs)

                weights_group = hf.create_group("WEIGHTS")
                weights_group.create_dataset('all_weights', shape=all_weights.shape,data=all_weights)

                unitary_group = hf.create_group("UNITARY")
                

                if self.chromatism == 'poly':
                    unitary_group.create_dataset('sampling_wl', data=self.sampling_wl)
                    unitary_group.create_dataset('spectral_types', data=self.spectral_types)

                if self.chromatism == 'poly':
                    hf.create_dataset('source', data=self.source)
                    hf.create_dataset('sampling_wl', data=self.sampling_wl)
                    hf.create_dataset('spectral_types', data=self.spectral_types)

                hf.create_dataset('n_weights', data=self.n_weights)
                hf.create_dataset('size_pic', data=self.size_pic)

                # Writing metadata
                attrs = vars(self.ZPSF)
                parms = hf.create_group('parameters')

                for k, v in attrs.items():
                    parms.attrs[k] = v



            # # Creating dimensions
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

        # def get_random(self):
    #     coefs = generate_coefficients(self.wfe_budget, sec_factor=1.0)
    #     psf = self.obj.compute_psf()
    #     return psf 
    #     pass

    # def get_npsfs(self,N_psfs):

    #     self.all_psfs = np.zeros([N_psfs, self.size_psf, self.size_psf])
    #     self.all_weights = np.zeros([N_psfs,self.max_J])

    #     items = [(size_psfs,generate_coefficients(self.wfe_budget, sec_factor=1.0)) for _ in range(N_psfs)]
    #     with Pool(cpu_count()-1) as pool :
    #         results = list(tqdm(pool.imap(starmap_func_star, items),total=N_psfs))

    #         for i,result in enumerate(results):
    #             all_weights[i] , all_psfs[i] = result
    #     pass

    # def save_psfs(self,psfs):
    #     self.all_psfs
    #     filename_psfs = "psfs"

    #     np.save(os.path.join(path,subfolder_data,filename_psfs+".npy"),psfs)
    #     pass

size_psf = 32
wfe_budget = [0, 100,100, 50,50,50, 36,36,36,36]
num_psfs = int(1e5)


source = 2e-6 # wavelength in nm, monochromatic
source = 'random_uniform' # all spectral types with equal probability

# gen = PSF_Generator(size_psf = size_psf, wfe_budget = wfe_budget, source = source, N_psfs = num_psfs)
# gen.write_database()