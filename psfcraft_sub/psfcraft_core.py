
import poppy 


class TelescopeInstrument(poppy.instrument.Instrument):
    """ A generic telescope instrument class. This is intended to be subclassed to define specific instruments."""
    filter_list = None
    """List of available filter names for this instrument"""
    pixelscale = 0.025
    """Detector pixel scale, in arcseconds/pixel (default: 0.025)"""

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

    def __init__(self, name="", *args, **kwargs):
        self.name = name

        self.pupil = None
        self.pupilopd = None

        self.options = {}
        self.filter_list, self._synphot_bandpasses = self._get_filter_list()  # List of available filter names

        # create private instance variables. These will be
        # wrapped just below to create properties with validation.
        self._filter = None
        self._rotation = None
        # for caching synphot results.
        self._spectra_cache = {}
        self.filter = self.filter_list[0]

        self.optsys = None  # instance attribute for Optical System

        # self.filter_list = ['u', 'g', 'r', 'i', 'z', 'y', 'J', 'H', 'K', 'Ks', 'Kp', 'Kp1', 'Kp2', 'Kp3', 'Kp4', 'Kp5']

    # def __str__(self):
    #     return "Instrument name=" + self.name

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
    
    def _get_filter_list(self):
        pass




