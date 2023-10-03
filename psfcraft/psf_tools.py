
import numpy as np 
from netCDF4 import Dataset
import os 
import poppy

from constants import telescope_diameter,detector_pixel_scale,telescope_focal_length,detector_size

# path_datadec = os.environ['path_data']
path_datadec = "/datadec/cppm/sauniere"
path_bdd = os.path.join(path_datadec,'BDD')



class PSF_Euclid:
    # def __init__(self):
    #     self.D = 140 #diameter of the aperture
    #     self.pix = 0.3 #plate scale, 0.3 arcsec/pixel for NISP
    #     self.f = 4125.3  #effective focal length      
    #     self.size = 128 #size of detector in pixels
    #     self.coefs = np.zeros(110)

    """
    This class is used to generate a PSF for the Euclid telescope.
    The PSF is calculated using the POPPY package.
    The optical system is defined in the optical_system() method.
    The PSF is calculated using the calc_psf() method.
    The coefficients of the Zernike polynomials are defined in the coefs attribute.    
    """

    def __init__(self):
        self.D = telescope_diameter #diameter of the aperture
        self.radius = self.D/2
        self.pix_scale = detector_pixel_scale #plate scale, 0.3 arcsec/pixel for NISP
        self.f = telescope_focal_length  #effective focal length      
        self.size = detector_size #size of detector in pixels
        # self.fov = 3 #field of view in arcsec
        self.coefs = np.zeros(110)


    def optical_compounds_v1(self):
        first = poppy.CircularAperture(radius=self.radius)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.radius,
                                                    # secondary_radius=0.3*u.m,
                                                    support_angle=(0, 240, 120), # clockwise starting from top 
                                                    support_width=[0.03, 0.03, 0.03],
                                                    support_offset_x=[-0.102, 0., 0.05],
                                                    support_offset_y=[-0., 0.105, -0.085],
                                                    )
        return [first,second]

    def optical_compounds_v2(self):
        first = poppy.CircularAperture(radius=self.radius) # pupil radius in meters
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.radius, # secondary radius in meters
                                             support_angle=(0, 240, 120), # clockwise starting from top 
                                             support_width=[0.03, 0.03, 0.03],
                                            )
        return [first,second]
    
    def optical_compounds_v3(self):
        pass
        
    def compute_optical_compound(self,add_wfe=True,osys_version="1"):
        wfe = poppy.ZernikeWFE(radius=self.radius, coefficients=self.coefs)
        list_optical_compounds = getattr(self,"optical_compounds_v"+osys_version)()
        op_comp = poppy.CompoundAnalyticOptic( opticslist= list_optical_compounds+[wfe] if add_wfe else list_optical_compounds, name='Euclid Mirrors') # combine into one optic
        return op_comp
    
    def compute_optical_system(self,add_wfe=True,osys_version="1"):
        osys = poppy.OpticalSystem()
        optical_compound = self.compute_optical_compound()
        osys.add_pupil(optical_compound)
        osys.add_detector(pixelscale=self.pix_scale, 
                        fov_arcsec=1  # image plane coordinates in arcseconds
                        )
        return osys

    def compute_psf(self,wavelengths,add_wfe=True,osys_version="1"): #calculate the PSF
        list_optical_compounds = getattr(self,"optical_compounds_v"+osys_version)()
        osys = self.compute_optical_system(add_wfe,osys_version)

        # psf , [aperture,wavefront,last] = osys.calc_psf(wavelength=WAVELENGTH, display=False,return_intermediates=True)
        psf = osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
        # wavefront.normalize()
        # wfe = wavefront.wfe
        # self.wfe = wfe

        return psf[0].data
    

    
    # def 
  

         
    def ocomp_osys(self,ocomp):
        osys = poppy.OpticalSystem()
        osys.add_pupil(ocomp)
        osys.add_detector(pixelscale=self.pix_scale, 
                        fov_arcsec=1  # image plane coordinates in arcseconds
                        )
        return osys
    
    def osys_psf(self,osys,wavelengths):
        psf = osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
        return psf[0].data
    

    def compute_psf(self,wavelengths,add_wfe=True,osys_version="1"):
        ocomp = self.compute_optical_compound()
        osys = self.ocomp_osys(ocomp)
        psf = self.osys_psf(osys,wavelengths)
        return psf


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
    obj = PSF_Euclid()
    obj.size = size_psf
    obj.coefs = coefs_list
    psf = obj.PSF()
    J = len(wfe_budget)
    coefficients = obj.coefs[:J]
    # obj.reset_coefs()
    return coefficients,psf

def starmap_func_star(args):
    return starmap_func(*args)













