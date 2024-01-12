
import poppy
from astropy import units as u
from .constants import FILTER_Y_CUTS, FILTER_J_CUTS, FILTER_H_CUTS, GRISM_BGS_CUTS, GRISM_RGS_CUTS

def other_function(x,y, wavelength, optic):
    # do stuff
    transmission = 0
    return transmission

def some_function(x,y, wavelength, optic):
    # do stuff
    opd = 0
    return opd

class myCustomOptic(poppy.AnalyticOpticalElement):
    def __init__(self, *args, **kwargs):
        """ Save adjustable parameters as attributes. """
        super().__init__(**kwargs)

    def get_opd(self,wave):
        y, x = self.get_coordinates(wave)
        opd = some_function(x,y, wave.wavelength, self)
        return opd

    def get_transmission(self, wave):
        y, x = self.get_coordinates(wave)
        transmission = other_function(x,y, wave.wavelength, self)
        return transmission

    # behind the scenes poppy  will calculate:
    #    phasor = transmission = np.exp(1.j * 2 * np.pi / wave.wavelength * opd)

# osys = poppy.OpticalSystem(pupil_diameter=2.4*u.m)
myoptic = myCustomOptic()
myoptic.pupil_diam = 2.4*u.m   # or set this in your class' init
osys = poppy.OpticalSystem()
osys.add_pupil(myoptic)

import poppy
import astropy.units as u

class EuclidInstrument(poppy.Instrument):
    def __init__(self, pixelscale=0.1, filter_name='VIS'):
        """
        Initialize the EuclidInstrument.

        Args:
            pixelscale (float): Pixel scale in arcseconds/pixel.
            filter_name (str): Initial filter name.
        """
        self.name = 'Euclid Space Telescope'
        self.pixelscale = pixelscale * u.arcsec
        self.filter_name = filter_name
        super(EuclidInstrument, self).__init__()

    def _getOpticalSystem(self, options):
        """
        Build and configure the Euclid optical system.

        Args:
            options (dict): Configuration options.

        Returns:
            poppy.OpticalSystem: Configured optical system.
        """
        # Create and configure the Euclid optical system.
        euclid_telescope = poppy.third_party.euclid.euclid_telescope()
        optical_system = poppy.OpticalSystem(oversample=2)
        optical_system.add_pupil(euclid_telescope)

        # Apply any additional configuration based on options.
        if 'offset' in options:
            optical_system.source_offset = options['offset']
        if 'pupil_shift' in options:
            optical_system.pupil_shift = options['pupil_shift']

        # Apply the selected filter.
        if self.filter_name:
            filter_data = poppy.utils.read_filter(self.filter_name)
            optical_system.add_image(filter_data)

        return optical_system

    # def _getFilterList(self):
    #     """
    #     Define available filters for Euclid.

    #     Returns:
    #         list of str: List of available filter names.
    #     """
    #     # Define the available filters for Euclid.
    #     return ['VIS', 'NIR']
    
    def _getFilterList(self):
        filter_list = {
            'VIS': [550, 950],  # Define the VIS filter with lower and upper wavelengths in nm
            'Y': [FILTER_Y_CUTS[0], FILTER_Y_CUTS[1]],  # Use the provided Y filter bounds
            'J': [FILTER_J_CUTS[0], FILTER_J_CUTS[1]],  # Use the provided J filter bounds
            'H': [FILTER_H_CUTS[0], FILTER_H_CUTS[1]],  # Use the provided H filter bounds
            'BGS': [GRISM_BGS_CUTS[0], GRISM_BGS_CUTS[1]],  # Use the provided BGS filter bounds
            'RGS': [GRISM_RGS_CUTS[0], GRISM_RGS_CUTS[1]]   # Use the provided RGS filter bounds
        }, 
        return filter_list

    def calc_psf(self, filter_name=None, **kwargs):
        """
        Calculate the PSF for a specified filter.

        Args:
            filter_name (str): Filter name. If not provided, the filter_name from the constructor is used.
            **kwargs: Additional options for the calculation.

        Returns:
            poppy.FresnelWavefront: PSF wavefront.
        """
        if filter_name is not None:
            self.filter_name = filter_name

        options = {}
        if 'offset' in kwargs:
            options['offset'] = kwargs['offset']
        if 'pupil_shift' in kwargs:
            options['pupil_shift'] = kwargs['pupil_shift']

        optical_system = self._getOpticalSystem(options)
        psf = optical_system.calc_psf(oversample=2, display=False)

        return psf
    

# Example usage:
euclid_inst = EuclidInstrument(pixelscale=0.1, filter_name='J')
psf = euclid_inst.calc_psf()
psf.display()
