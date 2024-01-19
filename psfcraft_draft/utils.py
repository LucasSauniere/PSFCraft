
############################### USUAL PATHS ##########################################

import os
global_path = "/datadec/cppm/sauniere/PSFCraft"

# def get_path_data(optics_name):
#     """
#     Returns the path to the data folder for the given optical system.
#     """
#     return os.path.join(global_path,optics_name,'Datasets')

get_path_data = lambda optics_name : os.path.join(global_path,optics_name,'Datasets')
get_path_model = lambda optics_name : os.path.join(global_path,optics_name,'Models')

# subfolder_data = "Datasets"
# subfolder_models = "Models"

# # path_data = os.path.join(global_path,subfolder_data)
# # path_models = os.path.join(global_path,subfolder_models)




############################### DATASET TOOLS ##########################################




############################### STARS SIMULATION ##########################################

import numpy as np

from astropy import units as u
from astropy.modeling import models

def planck_law_scratch(wav,T):
    """
    Compute the Spectral radiance of a black body using Planck's law for a given temperature T from the equation

    Units : 
        - input : wav in m, T in K
        - output : kW.sr-1.m-2.nm-1
    """
    import numpy as np
    from astropy.constants import c,h,k_B
    c,h,k = c.value,h.value,k_B.value
    B_v = 2*h*c**2 / (wav**5 * (np.exp(h*c/(wav*k*T)) - 1))
    return B_v*1e-12 # multiplied by 1e-12 to go from W.sr-1.m-2.Hz-1 to kW.sr-1.m-2.nm-1


def planck_law_astropy(wav,T):
    """
    Computes the Spectral radiance of a black body using Planck's law for a given temperature T with astropy package
    Wavelengths must be in meters.
    Returns the radiance in erg / (Hz s sr cm2)
    """
    bb = models.BlackBody(temperature=T*u.K)
    return bb(wav * u.m) 

# from .constants import FILTER_Y_CUTS,FILTER_J_CUTS,FILTER_H_CUTS

def generate_star_spectrum(filter_name,T,sampling=50):
    '''
    Computes the flux of a star for a given filter and temperature.
        - filter_name : Y,J,H
        - T : temperature in Kelvin
        # - sampling : sampling of the spectrum in nm

    The sampling is nothing more than the interval between wavelengths in nm.
    Returns the wavelengths (in meters) and spectrum in units of erg / (Hz s sr cm2)
    '''
    import psfcraft.constants as csts
    filter_bounds = getattr(csts,'FILTER_'+str(filter_name).upper()+'_CUTS')
    lam_inf , lam_sup = filter_bounds[0]*1e-9 , filter_bounds[1]*1e-9
    # print(lam_inf , lam_sup)
    wavs = np.arange(lam_inf , lam_sup,sampling*1e-9)
    # print(wavs)
    spectrum = planck_law_astropy(wavs,T)
    return wavs,spectrum


def generate_random_star_spectrum(filter_name,star_type,sampling=50):
    import psfcraft.constants as csts
    import random
    
    spec = generate_star_spectrum(filter_name,random.choice(csts.STELLAR_AVERAGE_TEMPERATURES),sampling=sampling)


    return True



############################### NOISE IMPLEMENTATION ##########################################


def add_noise(img,SNR):
    # Calculate the signal power
    signal_power = np.sqrt(np.sum(img**2))
    # Calculate the noise power
    noise_power = signal_power/SNR
    # Generate Gaussian noise
    noise = np.random.normal(
        scale=noise_power, size=img.shape)
    # Add the noise to the image
    noisy_img = img + noise

    return(noisy_img)

def arrs_add_noise(arrays,SNR):
    """
    Adds random noise to each image resulting in a required SNR.
    """
    noisy_arrays = np.zeros(arrays.shape)
    for i in range(arrays.shape[0]):
        noisy_arrays[i] = add_noise(arrays[i],SNR)
    return(noisy_arrays)

############################### ZERNIKE POLYNOMIALS VOCABULARY ##########################################

# List given with the Noll index order of the aberrations names
list_aberrations = ['piston', 'tip', 'tilt', 'defocus', 'oblique astigmatism', 'vertical astigmatism', 'vertical coma', 'horizontal coma', 'vertical trefoil', 
                    'oblique trefoil', 'primary spherical', 'vertical secondary astigmatism', 'oblique secondary astigmatism', 'vertical quadrafoil', 'oblique quadrafoil', 
                    'horizontal secondary coma', 'vertical secondary coma', 'horizontal secondary trefoil', 'vertical secondary trefoil', 'secondary spherical',
                    'oblique tertiary astigmatism', 'vertical tertiary astigmatism', 'oblique secondary quadrafoil', 'vertical secondary quadrafoil', 
                    'vertical tertiary coma', 'horizontal tertiary coma', 'vertical tertiary trefoil', 'horizontal tertiary trefoil', 
                    'tertiary spherical', 'vertical quaternary astigmatism', 'oblique quaternary astigmatism', 'horizontal quaternary coma', 
                    'vertical quaternary coma', 'horizontal quaternary trefoil', 'vertical quaternary trefoil', 'quaternary spherical']
list_aberrations = [aberration.title() for aberration in list_aberrations][1:]

def synth_aberration(aberration):
    aberration = aberration.replace('Vertical','V.').replace('Horizontal','H.').replace('Oblique','Ob.')
    aberration = aberration.replace('Primary','1st').replace('Secondary','2nd').replace('Tertiary','3rd').replace('Quaternary','4th')
    aberration = aberration.replace('Astigmatism','Astig.').replace('Coma','Coma').replace('Trefoil','Trefoil').replace('Spherical','Sph.').replace('Quadrafoil','Quadrafoil')
    return aberration

list_aberrations_short = [synth_aberration(abb) for abb in list_aberrations]



############################### GRAPHICS ##########################################


import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import matplotlib.cm as cmx

from astropy.io import fits

import poppy

import logging
_log = logging.getLogger('poppy')


def plot_psf(image):
    """
    Plots a PSF image.
    """
    plt.figure(figsize=(10,10))
    plt.imshow(image, norm=colors.LogNorm(), cmap='jet')
    plt.colorbar(fraction=0.046, pad=0.04)
    plt.show()

def imshow_with_mouseover(image0, ax=None, *args, **kwargs):
    """Wrapper for matplotlib imshow that displays the value under the
    cursor position

    Wrapper for pyplot.imshow that sets up a custom mouseover display
    formatter so that mouse motions over the image are labeled in the
    status bar with pixel numerical value as well as X and Y coords.
    """
    if ax is None:
        ax = plt.gca()

    # image = accel_math.ensure_not_on_gpu(image0)
    image = image0.copy()

    ax.imshow(image, *args, **kwargs)
    aximage = ax.images[0].properties()['array']
    # need to account for half pixel offset of array coordinates for mouseover relative to pixel center,
    # so that the whole pixel from e.g. ( 1.5, 1.5) to (2.5, 2.5) is labeled with the coordinates of pixel (2,2)

    # We use the extent and implementation to map back from the data coord to pixel coord
    # There is probably an easier way to do this...
    imext = ax.images[0].get_extent()  # returns [-X, X, -Y, Y]
    imsize = ax.images[0].get_size()  # returns [sY, sX]g

    def report_pixel(x, y):
        # map data coords back to pixel coords
        # and be sure to clip appropriately to avoid array bounds errors
        img_y = np.floor((y - imext[2]) / (imext[3] - imext[2]) * imsize[0])
        img_y = int(img_y.clip(0, imsize[0] - 1))

        img_x = np.floor((x - imext[0]) / (imext[1] - imext[0]) * imsize[1])
        img_x = int(img_x.clip(0, imsize[1] - 1))

        return "(%6.3f, %6.3f)     %-12.6g" % (x, y, aximage[img_y, img_x])

    ax.format_coord = report_pixel
    return ax

def measure_centroid(HDUlist_or_filename=None, ext=0, slice=0, boxsize=20, verbose=False, units='pixels',
                     relativeto='origin', **kwargs):
    """ Measure the center of an image via center-of-mass

    The centroid method used is the floating-box center of mass algorithm by
    Jeff Valenti et al., which has been adopted for JWST target acquisition
    measurements on orbit.
    See JWST technical reports JWST-STScI-001117 and JWST-STScI-001134 for details.

    Parameters
    ----------
    HDUlist_or_filename : string
        Either a fits.HDUList object or a filename of a FITS file on disk
    ext : int
        Extension in that FITS file
    slice : int, optional
        If that extension is a 3D datacube, which slice (plane) of that datacube to use
    boxsize : int
        Half box size for centroid
    relativeto : string
        either 'origin' for relative to pixel (0,0) or 'center' for relative to image center. Default is 'origin'
    units : string
        either 'pixels' for position in pixels or 'arcsec' for arcseconds.
        Relative to the relativeto parameter point in either case.
    verbose : bool
        Be more verbose


    Returns
    -------
    CoM : array_like
        [Y, X] coordinates of center of mass.

    """
    from poppy.fwcentroid import fwcentroid

    if isinstance(HDUlist_or_filename, str):
        HDUlist = fits.open(HDUlist_or_filename)
        image = HDUlist[ext].data
    elif isinstance(HDUlist_or_filename, fits.HDUList):
        HDUlist = HDUlist_or_filename
        image = HDUlist[ext].data
    elif isinstance(HDUlist_or_filename, (np.ndarray)):
        HDUlist = None
        image = HDUlist_or_filename
    else:
        raise ValueError("input must be a filename or HDUlist or numpy array")


    if image.ndim >= 3:  # handle datacubes gracefully
        image = image[slice, :, :]

    cent_of_mass = fwcentroid(image, halfwidth=boxsize, **kwargs)

    if verbose:
        print("Center of mass: (%.4f, %.4f)" % (cent_of_mass[1], cent_of_mass[0]))

    if relativeto == 'center':
        imcen = np.array([(image.shape[0] - 1) / 2., (image.shape[1] - 1) / 2.])
        cent_of_mass = tuple(np.array(cent_of_mass) - imcen)

    if units == 'arcsec':
        try : 
            pixelscale = HDUlist[ext].header['PIXELSCL']
            cent_of_mass = tuple(np.array(cent_of_mass) * pixelscale)
            return pixelscale,cent_of_mass
        except :
            return None,cent_of_mass
    


def display_psf(hdulist_or_filename, ext=0, vmin=1e-7, vmax=1e-1,
                scale='log', cmap=None, title=None, imagecrop=None,
                adjust_for_oversampling=False, normalize='None',
                crosshairs=False, markcentroid=False, colorbar=True,
                colorbar_orientation='vertical', pixelscale='PIXELSCL',
                ax=None, return_ax=False, interpolation=None, cube_slice=None,
                angular_coordinate_unit=u.arcsec):
    """Display nicely a PSF from a given hdulist or filename

    This is extensively configurable. In addition to making an attractive display, for
    interactive usage this function provides a live display of the pixel value at a
    given (x,y) as you mouse around the image.

    Parameters
    ----------
    hdulist_or_filename : fits.hdulist or string
        FITS file containing image to display.
    ext : int
        FITS extension. default = 0
    vmin, vmax : float
        min and max for image display scaling
    scale : str
        'linear' or 'log', default is log
    cmap : matplotlib.cm.Colormap instance or None
        Colormap to use. If not given, taken from user's
        `poppy.conf.cmap_sequential` (Default: 'gist_heat').
    title : string, optional
        Set the plot title explicitly.
    imagecrop : float
        size of region to display (default is whole image)
    adjust_for_oversampling : bool
        rescale to conserve surface brightness for oversampled PSFs?
        (Making this True conserves surface brightness but not
        total flux.) Default is False, to conserve total flux.
    normalize : string
        set to 'peak' to normalize peak intensity =1, or to 'total' to
        normalize total flux=1. Default is no normalization.
    crosshairs : bool
        Draw a crosshairs at the image center (0, 0)? Default: False.
    markcentroid : bool
        Draw a crosshairs at the image centroid location?
        Centroiding is computed with the JWST-standard moving box
        algorithm. Default: False.
    colorbar : bool
        Draw a colorbar on the image?
    colorbar_orientation : 'vertical' (default) or 'horizontal'
        How should the colorbar be oriented? (Note: Updating a plot and
        changing the colorbar orientation is not supported. When replotting
        in the same axes, use the same colorbar orientation.)
    pixelscale : str or float
        if str, interpreted as the FITS keyword name for the pixel scale in arcsec/pixels.
        if float, used as the pixelscale directly.
    ax : matplotlib.Axes instance
        Axes to display into.
    return_ax : bool
        Return the axes to the caller for later use? (Default: False)
        When True, this function returns a matplotlib.Axes instance, or a
        tuple of (ax, cb) where the second is the colorbar Axes.
    interpolation : string
        Interpolation technique for PSF image. Default is None,
        meaning it is taken from matplotlib's `image.interpolation`
        rcParam.
    cube_slice : int or None
        if input PSF is a datacube from calc_datacube, which slice
        of the cube should be displayed?
    angular_coordinate_unit : astropy Unit
        Coordinate unit to use for axes display. Default is arcseconds.
    """
    if isinstance(hdulist_or_filename, str):
        hdulist = fits.open(hdulist_or_filename)
    elif isinstance(hdulist_or_filename, fits.HDUList):
        hdulist = hdulist_or_filename
    elif isinstance(hdulist_or_filename, (np.ndarray)):
        hdulist = None
    else : 
        raise ValueError("input must be a filename or FITS HDUList object")

    if hdulist is not None:
        # Get a handle on the input image
        if hdulist[ext].data.ndim == 2:
            im0 = hdulist[ext].data
            psf_array_shape = im0.shape
        elif hdulist[ext].data.ndim == 3:
            if cube_slice is None:
                raise ValueError("To display a PSF datacube, you must set cube_slice=<#>.")
            else:
                im0 = hdulist[ext].data[cube_slice]
                psf_array_shape = hdulist[ext].data.shape[1:]
        else:
            raise RuntimeError("Unsupported image dimensionality.")
        
    else : 
        im0 = hdulist_or_filename
        psf_array_shape = im0.shape

    # Normalization
    if adjust_for_oversampling:
        try:
            scalefactor = hdulist[ext].header['OVERSAMP'] ** 2
        except KeyError:
            _log.error("Could not determine oversampling scale factor; "
                       "therefore NOT rescaling fluxes.")
            scalefactor = 1
        im = im0 * scalefactor
    else:
        # don't change normalization of actual input array, work with a copy!
        im = im0.copy()

    if normalize.lower() == 'peak':
        _log.debug("Displaying image normalized to peak = 1")
        im /= im.max()
    elif normalize.lower() == 'total':
        _log.debug("Displaying image normalized to PSF total = 1")
        im /= im.sum()

    if scale == 'linear':
        norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
    else:
        norm = mpl.colors.LogNorm(vmin=vmin, vmax=vmax)

    if hdulist is not None:
        if isinstance(pixelscale, str):
            pixelscale = hdulist[ext].header[pixelscale]
        else:
            pixelscale = float(pixelscale)
    else:
        pixelscale = 0.298 # Euclid NISP resolution by default (in arcsec/pixel)

    if angular_coordinate_unit != u.arcsec:
        coordinate_rescale = (1 * u.arcsec).to_value(angular_coordinate_unit)
        pixelscale *= coordinate_rescale
    else:
        coordinate_rescale = 1
    halffov_x = pixelscale * psf_array_shape[1] / 2.0
    halffov_y = pixelscale * psf_array_shape[0] / 2.0

    unit_label = str(angular_coordinate_unit)
    extent = [-halffov_x, halffov_x, -halffov_y, halffov_y]

    if cmap is None:
        cmap = getattr(mpl.cm, poppy.conf.cmap_sequential)
    # update and get (or create) image axes
    ax = imshow_with_mouseover(
        im,
        extent=extent,
        cmap=cmap,
        norm=norm,
        ax=ax,
        interpolation=interpolation,
        origin='lower'
    )
    ax.set_xlabel(unit_label)

    if markcentroid:
        _log.info("measuring centroid to mark on plot...")
        # ceny, cenx = measure_centroid(hdulist, ext=ext, units='arcsec', relativeto='center', boxsize=20, threshold=0.1)
        if hdulist is not None:
            pixelscale_measure,cent_of_mass = measure_centroid(hdulist, ext=ext, units='arcsec', relativeto='center', boxsize=20, threshold=0.1)
        else : 
            pixelscale_measure,cent_of_mass = measure_centroid(im, units='arcsec', relativeto='center', boxsize=20, threshold=0.1)
            
        if (pixelscale_measure == None) and (hdulist == None) :
            pass
        else : 
            cent_of_mass = tuple(np.array(cent_of_mass) * pixelscale)

        ceny, cenx = cent_of_mass

        ceny *= coordinate_rescale  # if display coordinate unit isn't arcseconds, rescale the centroid accordingly
        cenx *= coordinate_rescale
        ax.plot(cenx, ceny, 'k+', markersize=15, markeredgewidth=1)
        _log.info("centroid: (%f, %f) " % (cenx, ceny))

    if imagecrop is not None:
        halffov_x = min((imagecrop / 2.0, halffov_x))
        halffov_y = min((imagecrop / 2.0, halffov_y))
    ax.set_xbound(-halffov_x, halffov_x)
    ax.set_ybound(-halffov_y, halffov_y)
    if crosshairs:
        ax.axhline(0, ls=':', color='k')
        ax.axvline(0, ls=':', color='k')
    if title is None:
        if hdulist is not None:
            try:
                fspec = "%s, %s" % (hdulist[ext].header['INSTRUME'], hdulist[ext].header['FILTER'])
            except KeyError:
                fspec = str(hdulist_or_filename)
            title = "PSF sim for " + fspec
        else : 
            title = "PSF"
    ax.set_title(title)

    if colorbar:
        if ax.images[0].colorbar is not None:
            # Reuse existing colorbar axes (Issue #21)
            colorbar_axes = ax.images[0].colorbar.ax
            cb = plt.colorbar(
                ax.images[0],
                ax=ax,
                cax=colorbar_axes,
                orientation=colorbar_orientation,
                fraction=0.046,
                pad=0.04,
            )
        else:
            cb = plt.colorbar(
                ax.images[0],
                ax=ax,
                orientation=colorbar_orientation,
                fraction=0.046,
                pad=0.04,
            )
        if scale.lower() == 'log':
            ticks = np.logspace(np.log10(vmin), np.log10(vmax), int(np.round(np.log10(vmax / vmin) + 1)))
            if colorbar_orientation == 'horizontal' and vmax == 1e-1 and vmin == 1e-8:
                ticks = [1e-8, 1e-6, 1e-4, 1e-2, 1e-1]  # looks better
            cb.set_ticks(ticks)
            cb.set_ticklabels(ticks)
        if normalize.lower() == 'peak':
            cb.set_label('Intensity relative to peak pixel')
        else:
            cb.set_label('Fractional intensity per pixel')

    if return_ax:
        if colorbar:
            return ax, cb
        else:
            return ax
        
# def plot_psf(image):
#     """
#     Plots a PSF image using holoviews.
#     """
#     import holoviews as hv
#     hv.extension('bokeh')
#     hv.output(size=200)
#     hv.output(backend='bokeh')
#     im_view = hv.Image(image).opts(colorbar=True, cmap='jet', logz=True, width=500, height=500, colorbar_opts={'title':'Intensity'})
#     return im_view