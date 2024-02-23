
############################### DICTIONNARIES ###############################

# Optical aberrations names given following the Noll indexation
Optical_aberration_names = [ name.title() for name in [
    'piston', 'tip', 'tilt', 'defocus', 'oblique astigmatism', 'vertical astigmatism', 'vertical coma', 'horizontal coma',
    'vertical trefoil', 'oblique trefoil', 'primary spherical', 'vertical secondary astigmatism',
    'oblique secondary astigmatism', 'vertical quadrafoil', 'oblique quadrafoil', 'horizontal secondary coma',
    'vertical secondary coma', 'horizontal secondary trefoil', 'vertical secondary trefoil', 'secondary spherical',
    'oblique tertiary astigmatism', 'vertical tertiary astigmatism', 'oblique secondary quadrafoil',
    'vertical secondary quadrafoil', 'vertical tertiary coma', 'horizontal tertiary coma', 'vertical tertiary trefoil',
    'horizontal tertiary trefoil', 'tertiary spherical', 'vertical quaternary astigmatism', 'oblique quaternary astigmatism',
    'horizontal quaternary coma', 'vertical quaternary coma', 'horizontal quaternary trefoil', 'vertical quaternary trefoil',
    'quaternary spherical'
]]
Aberrations_abbreviations = [('Vertical','V.'),('Horizontal','H.'),('Oblique','Ob.'),
                         ('Primary','1st'),('Secondary','2nd'),('Tertiary','3rd'),('Quaternary','4th'),
                         ('Astigmatism','Astig.'),('Coma','Coma'),
                         ('Trefoil','Trefoil'),('Spherical','Sph.'),('Quadrafoil','Quadrafoil')]

Optical_aberration_names_short = Optical_aberration_names
for old,new in Aberrations_abbreviations:
    Optical_aberration_names_short = [abb.replace(old,new) for abb in Optical_aberration_names_short]

############################### DISPLAY_UTILS ###############################

