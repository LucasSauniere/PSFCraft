



from psfcraft.utils import get_path_data
# from .utils import get_path_data
from psfcraft.optics import PSF_Euclid
from psfcraft.psf_core import generate_coefficients,generate_objects_parallel,psf_computation_parallel

import os ; import numpy as np
import h5py ; from tqdm import tqdm
from multiprocessing import Pool, cpu_count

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
            
            # # # Call class PSF_optics to create Initial object : 
            # # import importlib
            # # try : 
            # #     class_psf = getattr(importlib.import_module('psfcraft.optics'),"PSF_"+self.optics_name)
            # # except :
            # #     raise ValueError("The optical system "+self.optics_name+" does not exist.")
            # obj = class_psf(fov_pixels=self.size_psf)

            # obj = PSF_Euclid(fov_pixels=self.size_psf)

            obj = all_objects[0]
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


class PSF_Reader: # Written by Copilot 
    """
    This class is used to read the PSFs from a file.
    """

    def __init__(self, filename_psfs):
        self.filename_psfs = filename_psfs
        optics_name = filename_psfs.split("_")[0]
        self.filepath = os.path.join(get_path_data(optics_name),filename_psfs)
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"File not found: {self.filepath}")
        self.file = h5py.File(self.filepath, 'r')

        self.size_psf = self.file['METADATA']['size_psf'][()]
        self.N_orders = self.file['METADATA']['n_orders'][()]
        self.N_psfs = self.file['METADATA']['n_psfs'][()]
        self.max_J = self.file['METADATA']['max_J'][()]
        self.wfe_budget = self.file['METADATA']['wfe_budget'][()]
        self.chromatism = self.file['METADATA']['chromatism'][()]

        if self.chromatism == 'poly':
            self.sampling_wl = self.file['METADATA']['sampling_wl'][()]
            self.spectral_types = self.file['METADATA']['spectral_types'][()]
        else:
            self.source = self.file['METADATA']['wavelength'][()]

        self.all_psfs = self.file['DATA']['all_psfs'][()]
        self.all_oversamp_psfs = self.file['DATA']['all_psfs_oversamp'][()]
        self.all_weights = self.file['DATA']['all_weights'][()]

        self.psf_wo_aberration = self.file['METADATA']['PSF_wo_aberration'][()]

    def get_psf(self, index):
        """
        Returns the PSF at the given index.
        """
        return self.all_psfs[index]

    def get_weight(self, index):
        """
        Returns the weight at the given index.
        """
        return self.all_weights[index]

    def get_psf_wo_aberration(self):
        """
        Returns the PSF without aberration.
        """
        return self.psf_wo_aberration

    def get_psf_and_weight(self, index):
        """
        Returns the PSF and the weight at the given index.
        """
        return self.all_weights[index], self.all_psfs[index]

    def get_psf_and_weight_and_spectral_type(self, index):
        """
        Returns the PSF, the weight and the spectral type at the given index.
        """
        return self.all_weights[index], self.all_psfs[index], self.spectral_types[index]