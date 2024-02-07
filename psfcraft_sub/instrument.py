
import getpass
import os
import platform
import re
import time
import astropy.io.fits as fits
import astropy.units as units
import matplotlib.pyplot as plt
import numpy as np
import scipy.interpolate
import scipy.ndimage

try:
    import synphot
    _HAS_SYNPHOT = True
except ImportError:
    synphot = None
    _HAS_SYNPHOT = False

from . import poppy_core
from . import optics
from . import utils
from . import conf

import logging

_log = logging.getLogger('psfcraft')

__all__ = ['TelescopeInstrument']

class TelescopeInstrument(poppy_core.Instrument):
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

    """ A generic telescope instrument class. This is intended to be subclassed to define specific instruments."""
    filter_list = None
    """List of available filter names for this instrument"""
    pixelscale = 0.025
    """Detector pixel scale, in arcseconds/pixel (default: 0.025)"""

    def __init__(self, name="", *args, **kwargs):
        self.name = name

        self.pupil = optics.CircularAperture(*args, **kwargs)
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
        
        _log.info("Creating optical system model:")
