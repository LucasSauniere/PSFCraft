

import numpy as np 

def generate_coefficients(wfe_budget, sec_factor=1.0):
    """
    Generates a Numpy array of random coefficients for the Zernike polynomials following a uniform distribution.
    """
    return np.random.uniform(
        low=-1e-9 * np.array(wfe_budget) * sec_factor,
        high=1e-9 * np.array(wfe_budget) * sec_factor
    )

def generate_objects(size_psf, optics_version):
    """
    Generate a Point Spread Function (PSF) object based on specified parameters.

    Parameters:
    - size_psf (int): Size of the field of view in pixels for the PSF.
    - optics_version (str): Version of the optical system to be used.

    Returns:
    - PSF object: An object representing the Point Spread Function.

    Notes:
    - This function relies on the 'optics' module, particularly the 'PSF_Euclid' class.
    - The 'optics_version' parameter is used to determine the optical system version.
    - The function initializes the PSF object, computes optical components, and returns the final object.
    - If the specified optical system does not exist, a ValueError is raised.

    Example:
    >>> psf_object = generate_objects(size_psf=32, optics_version="version1")
    """
    from .optics import PSF_Euclid
    obj = PSF_Euclid(fov_pixels=size_psf)

    # # Call class PSF_optics to create Initial object : 
    # import importlib
    # try : 
    #     class_psf = getattr(importlib.import_module('psfcraft.optics'),"PSF_"+self.optics_name)
    # except :
    #     raise ValueError("The optical system "+self.optics_name+" does not exist.")
    # obj = class_psf(fov_pixels=self.size_psf)

    # obj.reset_coefs() # Reset the coefficients to zero in case they were not
    obj.compute_ocomp( osys_version=optics_version , add_wfe=True )
    obj.compute_osys()
    return obj

def generate_objects_parallel(args):
    """
    The generate_objects_parallel function is a wrapper for generate_objects in case it has plural arguments.
    It allows it to be used with the multiprocessing.Pool.imap() method for parallel processing.
    """
    return generate_objects(*args)


def psf_computation( 
        obj,
        coefs_list, 
        source, 
        ):
    """
    This function computes the PSF for a given set of Zernike coefficients.
    It is used in the PSF_Generator class and now it computes the PSF from an existing class just by modifying the coefficients.
    """
    osys = obj.osys
    from astropy import units as u

    try :
        index_plane_wfe = [osys.planes[i].name=='Zernike WFE' for i in range(len(osys.planes))].index(True)
        osys.planes[index_plane_wfe].coefficients = coefs_list * u.m
    except :
        index_plane_wfe = [osys.planes[0].opticslist[i].name=='Zernike WFE' for i in range(len(osys.planes[0].opticslist))].index(True)
        osys.planes[0].opticslist[index_plane_wfe].coefficients = coefs_list * u.m
    
    # Using astropy units
    # plane_wfe = osys.planes[index_plane_wfe]
    # Need to convert list to Astropy Quantity with unit meters because the coefficients are in meters
    # osys.planes[index_plane_wfe].coefficients = coefs_list * u.m

    # # Using poppy ZernikeWFE module
    # from poppy import ZernikeWFE
    # osys.planes[index_plane_wfe] = ZernikeWFE(radius=obj.r1, coefficients=coefs_list)

    obj.osys = osys
    obj.compute_psf(source)
    psf = obj.psf[0].data
    return psf



def psf_computation_parallel(args):
    """
    The psf_computation_parallel function is a wrapper for psf_computation in case it has plural arguments.
    It allows it to be used with the multiprocessing.Pool.imap() method for parallel processing.
    """
    return psf_computation(*args)



