


from psf_tools import PSF_Euclid , generate_coefficients
from utils import path_data
import numpy as np ; import os
from multiprocessing import Pool, cpu_count

from tqdm import tqdm

def starmap_func( size_psf , coefs_list, source):
    obj = PSF_Euclid(fov_pixels=size_psf)
    max_J = len(coefs_list)
    # obj.size = size_psf
    obj.coefs[:max_J] = coefs_list
    obj.compute_ocomp(add_wfe=True)
    obj.compute_osys()
    obj.compute_psf(source)
    psf = obj.psf[0].data
    coefficients = obj.coefs[:max_J]
    return coefficients,psf

def starmap_func_star(args):
    return starmap_func(*args)


class PSF_Generator : 
    """
    N_psfs : Number of PSFs to generate
    """
    def __init__(self, size_psf, wfe_budget,source,N_psfs,sampling_wl=None):
        # self.obj = PSF_Euclid()
        self.path = path_data
        self.wfe_budget = wfe_budget # Should be given in nanometers
        self.size_psf = size_psf
        self.max_J = len(wfe_budget)
        self.source = source
        self.N_psfs = N_psfs
        self.sampling_wl = sampling_wl # nm

        # self.type_source = "polychromatic" if type(source) == str else "monochromatic"
        # self.filename_psfs = "PSFCraft_monochromatic_"+str(N_psfs)+\
        #     "_psfs_"+str(self.size_psf)+"x"+str(self.size_psf)+"_J"+str(self.max_J)

        # pass

        self.filename_psfs =  "N" + str(self.size_psf) 
        self.filename_psfs += "_P"+format(self.N_psfs, '.0e').replace('+0','').replace('+','')
                        
        self.filename_psfs += "_ChP" if type(self.source) == str else '_ChM'

        self.filename_psfs += "_J" + str(self.j_max)
                        
        self.filename_psfs += "_Dw" + str(int(self.sampling_wl)) + "nm" if type(self.source) == str else ""

        self.filename_psfs += ".nc"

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
    
    def write_database(self):
        if not(self.existing_file()):
            all_psfs = np.zeros([self.N_psfs, self.size_psf, self.size_psf])
            all_weights = np.zeros([self.N_psfs,self.max_J])

            items = [(self.size_psf,generate_coefficients(self.wfe_budget, sec_factor=1.0),self.source) for _ in range(self.N_psfs)]
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(starmap_func_star, items),total=self.N_psfs))

                for i,result in enumerate(results):
                    all_weights[i] , all_psfs[i] = result

            full_filename_psfs = os.path.join(path_data,self.filename_psfs+".npz")

            np.savez(full_filename_psfs, psfs=all_psfs, weights=all_weights)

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