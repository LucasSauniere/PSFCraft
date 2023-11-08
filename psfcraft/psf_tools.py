
import numpy as np 
import os 
import poppy

# from . import constants as cst
import constants as cst

# telescope_diameter_1,telescope_diameter_2,detector_pixel_scale,telescope_focal_length,detector_size

# path_datadec = os.environ['path_data']
# path_datadec = "/datadec/cppm/sauniere"
# path_bdd = os.path.join(path_datadec,'BDD')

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

        self.D1 = cst.DIAMETER_PRIMARY_MIRROR  # Diameter of the primary mirror
        self.D2 = cst.DIAMETER_SECONDARY_MIRROR  # Diameter of the secondary mirror
        self.r1 = self.D1 / 2
        self.r2 = self.D2 / 2
        self.pix_scale = cst.DETECTOR_PIXEL_SCALE  # Plate scale, 0.3 arcsec/pixel for NISP
        self.f = cst.TELESCOPE_FOCAL_LENGTH  # Effective focal length
        self.size = cst.DETECTOR_SIZE  # Size of the detector in pixels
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
                        fov_arcsec=4.8  # image plane coordinates in arcseconds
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
















