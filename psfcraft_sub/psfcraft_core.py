

import poppy

import numpy as np

from collections import OrderedDict

import logging
_log = logging.getLogger('psfcraft')

class GenericTelescope(poppy.instrument.Instrument):
    name = "GenericTelescope"
    version = None

    pupil = None
    pupilopd = None

    options = {}
    filter_list = None
    pixelscale = 0.025

    wfe_coefficients = None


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

        self._rotation = None

    def __str__(self):
        return "<{name}: V{version}>".format(name=self.name, version=self.version)
    
    def _get_telescope_pupil(self):
        """ Return the telescope pupil, as an OpticalElement """
        return self.pupil
    
    def _get_telescope_aberrations(self):
        """ return OpticalElement modeling wavefront aberrations for a given instrument,
        based on Zernike Polynomials description of the WF.
        """
        if self.wfe_coefs_list is not None and sum(self.wfe_coefs_list )!=0: 
            return poppy.ZernikeWFE(radius=self.pupil_radius, coefficients=self.wfe_coefs_list)
        else : 
            return None
            # raise ValueError("No WFE coefficients provided for this instrument.")
        

    def _get_optical_system(self, fft_oversample=2, detector_oversample=None,
                            fov_arcsec=2, fov_pixels=None, options=None):
        """ Return an OpticalSystem instance corresponding to the instrument as currently configured.

        When creating such an OpticalSystem, you must specify the parameters needed to define the
        desired sampling, specifically the oversampling and field of view.

        Parameters
        ----------

        fft_oversample : int
            Oversampling factor for intermediate plane calculations. Default is 2
        detector_oversample: int, optional
            By default the detector oversampling is equal to the intermediate calculation oversampling.
            If you wish to use a different value for the detector, set this parameter.
            Note that if you just want images at detector pixel resolution you will achieve higher fidelity
            by still using some oversampling (i.e. *not* setting `oversample_detector=1`) and instead rebinning
            down the oversampled data.
        fov_pixels : float
            Field of view in pixels. Overrides fov_arcsec if both set.
        fov_arcsec : float
            Field of view, in arcseconds. Default is 2


        Returns
        -------
        osys : poppy.OpticalSystem
            an optical system instance representing the desired configuration.

        """

        _log.info("Creating optical system model:")

        self._extra_keywords = OrderedDict()  # Place to save info we later want to put
                                              # into the FITS header for each PSF.

        if options is None: options = self.options
        if detector_oversample is None: detector_oversample = fft_oversample

        _log.debug("Oversample: %d  %d " % (fft_oversample, detector_oversample))
        optsys = poppy.OpticalSystem(
            name='{telescope}+{version}'.format(telescope=self.name, version=self.version),
            oversample=fft_oversample
        )
        # For convenience offsets can be given in cartesian or radial coords
        if 'source_offset_x' in options or 'source_offset_y' in options:
            offx = options.get('source_offset_x', 0)
            offy = options.get('source_offset_y', 0)
            optsys.source_offset_r = np.sqrt(offx ** 2 + offy ** 2)
            optsys.source_offset_theta = np.rad2deg(np.arctan2(-offx, offy))
            _log.debug("Source offset from X,Y = ({}, {}) is (r,theta) = {},{}".format(
                offx, offy, optsys.source_offset_r, optsys.source_offset_theta))
        if 'source_offset_r' in options:
            optsys.source_offset_r = options['source_offset_r']
        if 'source_offset_theta' in options:
            optsys.source_offset_theta = options['source_offset_theta']

        # ---- Add the telescope pupil
        _log.debug("Adding the telescope pupil.")
        pupil_optic = self._get_telescope_pupil()
        optsys.add_pupil(pupil_optic)

        # ---- Add the telescope aberrations
        if self.wfe_coefficients is not None and sum(self.wfe_coefficients )!=0:
            _log.debug("Adding the telescope aberrations.")
            tel_abberations = self._get_telescope_aberrations()
            optsys.add_pupil(tel_abberations)

        # pupil_rms_wfe_nm = np.sqrt(np.mean(pupil_optic.opd[pupil_optic.amplitude == 1] ** 2)) * 1e9
        # self._extra_keywords['TEL_WFE'] = (pupil_rms_wfe_nm, '[nm] Telescope pupil RMS wavefront error')

        if hasattr(pupil_optic, 'header_keywords'):
            self._extra_keywords.update(pupil_optic.header_keywords())

        # self.pupil_radius = pupil_optic.pupil_diam / 2.0

        # add coord transform from entrance pupil to exit pupil
        optsys.add_inversion(axis='y', name='OTE exit pupil', hide=True)

        # add rotation at this point, if present - needs to be after the exit pupil inversion.
        # Sign convention: Here we are rotating the *wavefront* so the sign is opposite the _rotation attribute,
        if self._rotation is not None:
            optsys.add_rotation(-self._rotation, hide=True)
            optsys.planes[-1].wavefront_display_hint = 'intensity'

        # # ---- Add defocus if requested
        # if 'defocus_waves' in options:
        #     defocus_waves = options['defocus_waves']
        #     defocus_wavelength = float(options['defocus_wavelength']) if 'defocus_wavelength' in options else 2.0e-6
        #     _log.info(f"Adding defocus of {defocus_waves:.3f} waves at {defocus_wavelength*1e6:.3f} microns" )
        #     lens = poppy.ThinLens(
        #         name='Defocus',
        #         nwaves=defocus_waves,
        #         reference_wavelength=defocus_wavelength,
        #         radius=self.pupil_radius
        #     )
        #     optsys.add_pupil(optic=lens)
        #     self._extra_keywords['DEFOCUS'] = (defocus_waves, '# of waves of defocus added')
        #     self._extra_keywords['DEFOC_WL'] = (defocus_wavelength, 'Wavelength reference for defocus added')

        # --- add the detector element.
        if fov_pixels is None:
            if not np.isscalar(fov_arcsec): fov_arcsec = np.asarray(fov_arcsec)  # cast to ndarray if 2D
            fov_pixels = np.round(fov_arcsec / self.pixelscale)
            if 'parity' in options:
                if options['parity'].lower() == 'odd' and np.remainder(fov_pixels, 2) == 0: fov_pixels += 1
                if options['parity'].lower() == 'even' and np.remainder(fov_pixels, 2) == 1: fov_pixels += 1
        else:
            pass

        optsys.add_detector(self.pixelscale, fov_pixels=fov_pixels,
                            oversample=detector_oversample,
                            name=self.name + " detector")

        return optsys
    
    def _addAdditionalOptics(self, optsys, oversample=2):
        """Add instrument-internal optics to an optical system, typically photographic or
        spectrographic in nature. This method must be provided by derived instrument classes.
        """
        raise NotImplementedError("needs to be subclassed.")

class NewtonianTelescope(GenericTelescope):
    name = "NewtonianTelescope"
    version = "1"

    primary_radius = 1.0
    secondary_radius = 0.1

    wfe_coefficients = [0.]

    def __init__(self, name=name, version=version, 
                 primary_radius=primary_radius,secondary_radius=secondary_radius,
                 wfe_coefficients=wfe_coefficients,
                 *args, **kwargs):
        
        # super().__init__(name=name, version=version, 
        #                  primary_radius=primary_radius,secondary_radius=secondary_radius,
        #                  *args, **kwargs)
        
        GenericTelescope.__init__(name=name, version=version, 
                         primary_radius=primary_radius,secondary_radius=secondary_radius,
                         wfe_coefficients=wfe_coefficients,
                         *args, **kwargs)
        self.name = name 
        self.version = version

        self.primary_radius = primary_radius
        self.secondary_radius = secondary_radius

        self.wfe_coefficients = wfe_coefficients

        from .optics import NewtonianTelescopeAperture
        self.pupil = NewtonianTelescopeAperture(primary_radius=primary_radius,secondary_radius=secondary_radius)
        self.pupil_radius = self.pupil.primary_radius # or primary_radius

        self.options['pupil_shift_x'] = 0.
        self.options['pupil_shift_y'] = 0.

        # self._detector_npixels = detector_npixels
        # self.detector_position = (int(self._detector_npixels//2), int(self._detector_npixels//2))

    def _get_default_fov(self):
        """ Return default FOV in arcseconds """
        return self.pixelscale*32 # default for all versions
        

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