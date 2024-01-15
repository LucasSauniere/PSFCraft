import numpy as np 
import poppy

import psfcraft.constants as cst
# from euclidpsf import constants as cst

poppy.conf.use_multiprocessing = True
poppy.conf.use_fftw = False


# NEW IDEA : Making the PSF_Object class the parent to child classes PSF_Euclid and PSF_Newton
# class PSF_Object : 
    
#         """
#         This class is used to generate a PSF for a given optical system.
#         The PSF is calculated using the POPPY package.
#         The optical system is defined in the optical_system() method.
#         The PSF is calculated using the compute_psf() method.
#         The coefficients of the Zernike polynomials are defined in the coefs attribute.    
#         """
#         def __init__(self,fov_pixels=32):
    
#             self.D1 = cst.DIAMETER_PRIMARY_MIRROR  # Diameter of the primary mirror
#             self.D2 = cst.DIAMETER_SECONDARY_MIRROR  # Diameter of the secondary mirror
#             self.r1 = self.D1 / 2
#             self.r2 = self.D2 / 2
#             self.pix_scale = cst.DETECTOR_PIXEL_SCALE  # Plate scale, 0.3 arcsec/pixel for NISP
#             self.f = cst.TELESCOPE_FOCAL_LENGTH  # Effective focal length
#             self.size = cst.DETECTOR_SIZE  # Size of the detector in pixels
#             self.fov = fov_pixels * self.pix_scale/2  # Field of view in pixels
#             # self.fov = 3 #field of view in arcsec
#             self.coefs = np.zeros(100)
    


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



class PSF_Newton : 

    """
    This class is used to generate a PSF produced by a Newton telescope with various spider configurations.
    It is inspired by the configurations found in this article : 
    "Diffraction effects of telescope secondary mirror spiders on various image-quality criteria"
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

    def optical_compounds_v1(self):
        '''
        Closest model, using that secondary area is 30% of primary area.
        Taking primary radius as 0.6m, then secondary radius is 0.199 m
        There is a doubt about the orientation of the secondary mirror. By default stars diffraction spikes are directed to the right with the angles attribute.
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
                                                    # support_angle=angles, # clockwise starting from top 
                                                    support_angle=[0,120,240], # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018],
                                                    # support_offset_x=[0.009, 0.042, -0.012],
                                                    )
        return [first,second]


    # def optical_compounds_v2(self):
    #     '''
    #     Secondary held by another circular support on one side.
    #     '''
    #     first = poppy.CircularAperture(radius=self.r1)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
    #                                                 support_angle=[0,120,240], # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018],
    #                                                 support_offset_x=[0.009, 0.042, -0.012],
    #                                                 )
    #     return [first,second]
    
    def optical_compounds_v3(self):
        '''
        4 branches spider.
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
                                                    support_angle=[0,90,180,270], # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018, 0.018],
                                                    )
        return [first,second]
    
    # def optical_compounds_v4(self):
    #     '''
    #     4 branches spider with secondary held by curved supports.
    #     '''
    #     first = poppy.CircularAperture(radius=self.r1)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
    #                                                 support_angle=[0,90,180,270], # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018, 0.018],
    #                                                 support_offset_x=[0.009, 0.042, -0.012, 0],
    #                                                 )
    #     return [first,second]
    
    def optical_compounds_v5(self):

        '''
        4 branches spider with shifted branches tangent to secondary mirror.
        '''
        first = poppy.CircularAperture(radius=self.r1)
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
                                                    support_angle=[0,90,180,270], # clockwise starting from top 
                                                    support_width=[0.018, 0.018, 0.018, 0.018],
                                                    support_offset_x=[0.009, 0.042, -0.012, 0],
                                                    )
        return [first,second]
    
    # def optical_compounds_v6(self):

    #     '''
    #     8 branches spider with shifted branches tangent to secondary mirror (star shape).
    #     '''
    #     first = poppy.CircularAperture(radius=self.r1)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.r2,
    #                                                 support_angle=[0,90,180,270], # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018, 0.018],
    #                                                 support_offset_x=[0.009, 0.042, -0.012, 0],
    #                                                 )
    #     return [first,second]

    def compute_ocomp(self, osys_version="1", add_wfe=True):
        wfe = poppy.ZernikeWFE(radius=self.r1, coefficients=self.coefs)
        list_optical_compounds = getattr(self, "optical_compounds_v" + osys_version)()
        op_comp = poppy.CompoundAnalyticOptic(opticslist=list_optical_compounds + [wfe] if add_wfe else list_optical_compounds, name='Euclid Mirrors') # Combine into one optic
        self.op_comp = op_comp #save the optical compounds
        # return op_comp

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