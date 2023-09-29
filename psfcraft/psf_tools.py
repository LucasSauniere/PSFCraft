
import numpy as np 
from netCDF4 import Dataset
import os 
import poppy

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

    def compute_psf(self): #calculate the PSF
        N_size = 32
        RADIUS = 1.0 # meters
        WAVELENGTH = 1000e-9 # meters
        # PIXSCALE = 0.01*ratio # arcsec / pix
        PIXSCALE = 0.05 # arcsec / pix
        FOV = N_size * PIXSCALE/2 # arcsec/
        # FOV = 3

        self.psf_calc = 'poppy'
        coefficients_sequence = self.coefs

        # Definition of the Optical System
        osys = poppy.OpticalSystem()
        osys.add_pupil( poppy.CircularAperture(radius=RADIUS))    # pupil radius in meters
        sec = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2,
                                             # secondary_radius=0.3*u.m,
                                             support_angle=(0, 240, 120), # clockwise starting from top 
                                             support_width=[0.03, 0.03, 0.03],
                                            #  support_offset_x=[-0.102, 0., 0.05],
                                            #  support_offset_y=[-0., 0.105, -0.085],
#                                              name='Complex secondary')
                                            )
        osys.add_pupil(sec)
        thinlens = poppy.ZernikeWFE(radius=RADIUS, coefficients=coefficients_sequence)
        osys.add_pupil(thinlens)
        osys.add_detector(pixelscale=PIXSCALE, fov_arcsec=FOV)  # image plane coordinates in arcseconds

        # psf , [aperture,wavefront,last] = osys.calc_psf(wavelength=WAVELENGTH, display=False,return_intermediates=True)
        psf = osys.calc_psf(wavelength=WAVELENGTH, display_intermediates=False,normalize='last')
        # wavefront.normalize()
        # wfe = wavefront.wfe
        # self.wfe = wfe

        return psf[0].data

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


def starmap_func(calc_psf_name , size_psf , wfe_budget, coefs_list):
    obj = PSF_poppy()
    obj.size = size_psf
    obj.coefs = coefs_list
    psf = obj.PSF()
    J = len(wfe_budget)
    coefficients = obj.coefs[:J]
    # obj.reset_coefs()
    return coefficients,psf

def starmap_func_star(args):
    return starmap_func(*args)