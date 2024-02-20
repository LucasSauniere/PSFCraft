

import poppy

class GenericTelescope(poppy.instrument.Instrument):
    name = "GenericTelescope"
    version = None

    pupil = None
    pupilopd = None

    options = {}
    filter_list = None
    pixelscale = 0.025

    def __init__(self, name=name, version=version,
                 primary_radius=None,secondary_radius=None,
                 *args, **kwargs):
        
        super().__init__(name=name, version=version,  
                         primary_radius=primary_radius,secondary_radius=secondary_radius,
                         *args, **kwargs)
        self.name = name
        self.version = version

        self.primary_radius = primary_radius
        self.secondary_radius = secondary_radius

    def __str__(self):
        return "<{name}: V{version}>".format(name=self.name, version=self.version)

class NewtonianTelescope(GenericTelescope):
    name = "NewtonianTelescope"
    version = "1"

    primary_radius = 1.0
    secondary_radius = 0.1

    wfe_coefficients = [0.]

    def __init__(self, name=name, version=version, 
                 primary_radius=primary_radius,secondary_radius=secondary_radius,
                 *args, **kwargs):
        
        super().__init__(name=name, version=version, 
                         primary_radius=primary_radius,secondary_radius=secondary_radius,
                         *args, **kwargs)
        self.name = name 
        self.version = version

        self.primary_radius = primary_radius
        self.secondary_radius = secondary_radius

        from .optics import NewtonianTelescopeAperture
        self.pupil = NewtonianTelescopeAperture(primary_radius=primary_radius,secondary_radius=secondary_radius)


    # def get_optical_system(self,fft_oversample=2, detector_oversample=None, fov_arcsec=2, fov_pixels=None,
    #                        options=None):
    #     pass
        
    def _get_optical_system(self, fft_oversample=2, detector_oversample=None, fov_arcsec=2, fov_pixels=None, options=None):
        # invoke superclass version of this
        # then add a few display tweaks
        optsys = GenericTelescope.get_optical_system(self,
                                                     fft_oversample=fft_oversample,
                                                     detector_oversample=detector_oversample,
                                                     fov_arcsec=fov_arcsec, fov_pixels=fov_pixels,
                                                     options=options)
        return optsys


    def _get_telescope_pupil(self):
        """ Return the telescope pupil, as an OpticalElement """
        return self.pupil
    
    def _get_telescope_aberrations(self):
        """ return OpticalElement modeling wavefront aberrations for a given instrument,
        based on Zernike Polynomials description of the WF.
        """
        # if not self.include_si_wfe:
        #     return None
        
        # elif self.wfe_coefs_list is not None:
        #     return poppy.ZernikeWFE(radius=self.pupil_radius, coefficients=self.wfe_coefs_list)
        
        # else:
        #     raise ValueError("No WFE coefficients available for this instrument.")
        if self.wfe_coefs_list is not None and sum(self.wfe_coefs_list )!=0: 
            return poppy.ZernikeWFE(radius=self.pupil_radius, coefficients=self.wfe_coefs_list)
        else : 
            return None
            # raise ValueError("No WFE coefficients available for this instrument.")