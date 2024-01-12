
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


import matplotlib.pyplot as plt
import matplotlib.colors as colors
import matplotlib.cm as cmx

def plot_psf(image):
    """
    Plots a PSF image.
    """
    plt.figure(figsize=(10,10))
    plt.imshow(image, norm=colors.LogNorm(), cmap='jet')
    plt.colorbar(fraction=0.046, pad=0.04)
    plt.show()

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