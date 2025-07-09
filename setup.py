from setuptools import setup 
  
setup( 
    name='psfcraft', 
    version='0.1', 
    description='A Python package to generate PSFs', 
    author='Lucas Sauniere', 
    author_email='sauniere@cppm.in2p3.fr', 
    packages=['psfcraft'], 
    install_requires=[ 
        'numpy',
        'pandas',
        'poppy',
        'mkdocs',
        'mkdocs-material',
        'mkdocstrings',
        'mkdocs-jupyter',
        'mkdocstrings-python',
        'h5py',
        'tqdm'
    ], 
    url = 'https://gitlab.in2p3.fr/sauniere/psfcraft',
    license = 'MIT',
    license_files = ('LICENSE.txt',),
) 