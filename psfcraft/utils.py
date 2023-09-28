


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
    Compute the Spectral radiance of a black body using Planck's law for a given temperature T with astropy package
    Returns the radiance in erg / (Hz s sr cm2)
    """
    bb = models.BlackBody(temperature=T*u.K)
    return bb(wav * u.m) 