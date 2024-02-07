
import poppy 


class TelescopeInstrument(poppy.instrument.Instrument):

    # name = "Generic Telescope"
    name = "Instrument"
    pupil = None
    "Aperture for this optical system. May be a FITS filename, FITS HDUList object, or poppy.OpticalElement"
    pupilopd = None
    """Pupil OPD for this optical system. May be a FITS filename, or FITS HDUList.
    If the file contains a datacube, you may set this to a tuple (filename, slice) to select a given slice, or else
    the first slice will be used."""
    options = {}
    """
    A dictionary capable of storing other arbitrary options, for extensibility. The following are all optional, and
    may or may not be meaningful depending on which instrument is selected.
    """



    def get_optical_system(self, fft_oversample=2, detector_oversample=None, fov_arcsec=2, fov_pixels=None,
                            options=None):
        
        
        return 

    def _get_filter_list(self):
        return ['V', 'R', 'I', 'J', 'H', 'K']

    def _get_default_nlambda(self):
        return 5

    def _get_default_fov(self):
        """ Return default FOV in arcseconds """
        return 1.0
    

class NewtonianTelescope(TelescopeInstrument):

    name = "Newtonian Telescope"
    pupil = poppy.CircularAperture(radius=3.0)
    """Aperture for this optical system. May be a FITS filename, FITS HDUList object, or poppy.OpticalElement"""
    pupilopd = None
    """Pupil OPD for this optical system. May be a FITS filename, or FITS HDUList.
    If the file contains a datacube, you may set this to a tuple (filename, slice) to select a given slice, or else
    the first slice will be used."""
    options = {}
    """
    A dictionary capable of storing other arbitrary options, for extensibility. The following are all optional, and
    may or may not be meaningful depending on which instrument is selected.
    """

    def __init__(self, *args, **kwargs):
        super(NewtonianTelescope, self).__init__(*args, **kwargs)
        self.psf = poppy.FresnelWavefront(beam_radius=3.0, wavelength=2.0e-6, npix=512)
        self.psf *= self.pupil
        self.psf.propagate_fresnel(1.0)
        self.psf = poppy.CircularAperture(radius=3.0)(self.psf)
        self.psf = poppy.WavelengthDependentOpticalSystem()
        self.psf.add_pupil(self.pupil)
        self.psf.add_detector(pixelscale=0.010, fov_arcsec=1.0, oversample=2)




