

from psf_tools import PSF_Generator
import ast # Makes it possible to convert string to list for wfe_budget

optics_name = str(input("Optics name: "))
optics_version = str(input("Optics version: "))

size_psf = int(input("Size of PSFs: "))
N_psfs = int(input("Number of PSFs: "))
wfe_budget = ast.literal_eval(input("WFE Budget: "))

# source = input("Source: str or float (e.g. 'Vega' or 550):")
# try:
#     source = float(source)
# except ValueError:
#     source = str(source)
source = ast.literal_eval(input("Source: str or float (e.g. 'Vega' or 550): "))
print(type(source),source)
if type(source) == float:
    # filter = input("Filter: str or list of floats (e.g. 'VIS' or [550, 700]): ")
    # try:
    #     filter_option = list(filter)
    # except ValueError:
    #     filter_option = str(filter)
    filter_option = ast.literal_eval(input("Filter: str or list of floats (e.g. 'VIS' or [550, 700]): "))

    sampling_wl = str(input("Sampling Wavelength: "))



# # Instantiate PSF_Generator
# psf_generator = PSF_Generator(
#     optics_name=optics_name,
#     optics_version=optics_version,
#     size_psf=size_psf,
#     N_psfs=N_psfs,
#     wfe_budget=wfe_budget,
#     source=source,
#     filter=filter_option,
#     sampling_wl=sampling_wl
# )

# # Generate and save PSFs
# psf_generator.write_database_hdf()