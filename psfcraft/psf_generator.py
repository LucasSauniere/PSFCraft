
import numpy as np 
from netCDF4 import Dataset
import os 

# path_datadec = os.environ['path_data']
path_datadec = "/datadec/cppm/sauniere"
path_bdd = os.path.join(path_datadec,'BDD')


class PSF_IMG:
    # constructor of Parent class
    def __init__(self):
        self.D = 140 #diameter of the aperture
        self.lam = 617.3*10**(-6) #wavelength of observation
        self.pix = 0.3 #plate scale, 0.3 arcsec/pixel for NISP
        self.f = 4125.3  #effective focal length      
        self.size = 128 #size of detector in pixels
        self.coefs = np.zeros(110)
        self.psf_calc = 'none' #calculate the PSF from scratch or with Poppy 'scratch' or 'poppy'

        # #  Dict containing all PSF_IMG parameters
        # self.dict_params = {
        #     'D' : 140, #diameter of the aperture
        #     'lam' : 617.3*10**(-6), #wavelength of observation
        #     'pix' : 0.3, #plate scale, 0.3 arcsec/pixel for NISP
        #     'f' : 4125.3,  #effective focal length      
        #     'size' : 128, #size of detector in pixels
        #     'coefs' : np.zeros(38),
        #     'psf_calc' : 'scratch', #calculate the PSF from scratch or with Poppy
        #     }
        # self.params_names = list(self.dict_params.keys())

    # def _set_default_(self):
    #     [self.D , self.lam , self.pix , self.f , self.size , self.coefs , self.psf_calc] = [self.dict_params[att] for att in self.params_names]

    # def retrieve_params(self):
    #     dict_params = {}
    #     for att in self.params_names:
    #         dict_params[att] = getattr(self, att)
    #     return dict_params

    def reset_coefs(self): #reset the coefficients to zero
        self.coefs = np.zeros(110)