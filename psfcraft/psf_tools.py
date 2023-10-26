
import numpy as np 
from netCDF4 import Dataset
import os 
import poppy

from constants import telescope_diameter_1,telescope_diameter_2,detector_pixel_scale,telescope_focal_length,detector_size

# path_datadec = os.environ['path_data']
path_datadec = "/datadec/cppm/sauniere"
path_bdd = os.path.join(path_datadec,'BDD')

poppy.conf.use_multiprocessing = True
poppy.conf.use_fftw = False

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
        self.D1 = telescope_diameter_1 #diameter of the primary mirror
        self.D2 = telescope_diameter_2 #diameter of the secondary mirror
        self.r1 = self.D1/2
        self.r2 = self.D2/2
        self.pix_scale = detector_pixel_scale #plate scale, 0.3 arcsec/pixel for NISP
        self.f = telescope_focal_length  #effective focal length      
        self.size = detector_size #size of detector in pixels
        # self.fov = 3 #field of view in arcsec
        self.coefs = np.zeros(110)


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
        Simple model using no offset for the secondary and three supports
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
    
    # def compute_optical_compound(self,add_wfe=True,osys_version="1"):
    #     wfe = poppy.ZernikeWFE(radius=self.radius, coefficients=self.coefs)
    #     list_optical_compounds = getattr(self,"optical_compounds_v"+osys_version)()
    #     op_comp = poppy.CompoundAnalyticOptic( opticslist= list_optical_compounds+[wfe] if add_wfe else list_optical_compounds, name='Euclid Mirrors') # combine into one optic
    #     return op_comp
    
    # def compute_optical_system(self,add_wfe=True,osys_version="1"):
    #     osys = poppy.OpticalSystem()
    #     optical_compound = self.compute_optical_compound()
    #     osys.add_pupil(optical_compound)
    #     osys.add_detector(pixelscale=self.pix_scale, 
    #                     fov_arcsec=1  # image plane coordinates in arcseconds
    #                     )
    #     return osys

    # def compute_psf(self,wavelengths,add_wfe=True,osys_version="1"): #calculate the PSF
    #     list_optical_compounds = getattr(self,"optical_compounds_v"+osys_version)()
    #     osys = self.compute_optical_system(add_wfe,osys_version)

    #     # psf , [aperture,wavefront,last] = osys.calc_psf(wavelength=WAVELENGTH, display=False,return_intermediates=True)
    #     psf = osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
    #     # wavefront.normalize()
    #     # wfe = wavefront.wfe
    #     # self.wfe = wfe

    #     return psf[0].data


    def compute_ocomp(self,osys_version="1",add_wfe=True):
        wfe = poppy.ZernikeWFE(radius=self.r1, coefficients=self.coefs)
        list_optical_compounds = getattr(self,"optical_compounds_v"+osys_version)()
        op_comp = poppy.CompoundAnalyticOptic( opticslist= list_optical_compounds+[wfe] if add_wfe else list_optical_compounds, name='Euclid Mirrors') # combine into one optic
        return op_comp
         
    def compute_osys(self,ocomp):
        osys = poppy.OpticalSystem()
        osys.add_pupil(ocomp)
        osys.add_detector(pixelscale=self.pix_scale, 
                        fov_arcsec=9.6  # image plane coordinates in arcseconds
                        )
        return osys

    def compute_psf(self,wavelengths,osys_version="1",add_wfe=True):
        ocomp = self.compute_ocomp(osys_version,add_wfe)
        osys = self.compute_osys(ocomp)
        psf = osys.calc_psf(wavelength=wavelengths, display_intermediates=False,normalize='last')
        return psf

    # def get_psf_data(self)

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













