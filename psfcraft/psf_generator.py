
import numpy as np 
from netCDF4 import Dataset
import os 
import poppy

poppy.conf.use_multiprocessing = True
poppy.conf.use_fftw = False

# path_datadec = os.environ['path_data']
path_datadec = "/datadec/cppm/sauniere"
path_bdd = os.path.join(path_datadec,'BDD')


class PSF_IMG:
    # constructor of Parent class
    def __init__(self):
        self.D = 140 #diameter of the aperture
        self.lam = 617.3*10**(-6) #wavelength of observation
        self.pix = 0.3 #plate scale, 0.3 arcsec/pixel for NISP
        self.f = 4125.3  #effective focal length      
        self.size = 128 #size of detector in pixels
        self.coefs = np.zeros(110)
        self.psf_calc = 'none' #calculate the PSF from scratch or with Poppy 'scratch' or 'poppy'

        # #  Dict containing all PSF_IMG parameters
        # self.dict_params = {
        #     'D' : 140, #diameter of the aperture
        #     'lam' : 617.3*10**(-6), #wavelength of observation
        #     'pix' : 0.3, #plate scale, 0.3 arcsec/pixel for NISP
        #     'f' : 4125.3,  #effective focal length      
        #     'size' : 128, #size of detector in pixels
        #     'coefs' : np.zeros(38),
        #     'psf_calc' : 'scratch', #calculate the PSF from scratch or with Poppy
        #     }
        # self.params_names = list(self.dict_params.keys())

    # def _set_default_(self):
    #     [self.D , self.lam , self.pix , self.f , self.size , self.coefs , self.psf_calc] = [self.dict_params[att] for att in self.params_names]

    # def retrieve_params(self):
    #     dict_params = {}
    #     for att in self.params_names:
    #         dict_params[att] = getattr(self, att)
    #     return dict_params

    def reset_coefs(self): #reset the coefficients to zero
        self.coefs = np.zeros(110)




class PSF_Gen : 
    """
    N_psfs : Number of PSFs to generate


    
    
    """

    def __init__(self):

        pass

    def get_random(self):
        pass

    def get_npsfs(self,N_psfs):
        pass




class PSF_Dbw :
    '''
    The following nomenclature is used :
    - BDD : database
    - DBW : database writer
    - DBR : database reader
    - PSF : point spread function
    - WFE : wavefront error

    The database contains plural files named after : 
    - mono or poly : orders used for the PSF calculation 
    - zern or ldhd : type of polynomials used for the PSF calculation
    - scratch or poppy : name of the computer used to calculate the PSF 
    - N : size of the image containing the PSF
    - P : number of PSFs in the file (optional, for poly only) 
    - j : minimum noll index of the polynomials used 
    - J : maximum noll index of the polynomials used
    - B : the wfe budget used to generate the PSF (optional, only for poly for now, default is 1e-7 for each order)

    '''

    def __init__(self,name_BDD,size_psf,wfe_budget=None):
        # self.path = "/renoir_data_01/sauniere/"
        self.name = name_BDD
        path = path_train if 'train' in name_BDD else (path_test if 'test' in name_BDD else (path_mono if 'mono' in name_BDD else path_poly))
        if path == path_mono or path == path_poly:
            path = os.path.join(path, 'zernike') if 'zern' in name_BDD else os.path.join(path, 'ldhd')
        self.path = path 

        self.name = name_BDD
        self.filepath = os.path.join(self.path,self.name)
        self.calc_psf_name = computer
        self.size_psf = size_psf
        self.wfe_budget = wfe_budget
 
        ZPSF = PSF_poppy()

        self.random_psfs = 'uniform'

    def existing_file(self):
        res = False
        print("\n\n")
        # If the file already exists, we ask the user if he wants to replace it
        if self.name in os.listdir(self.path):
            print("BDD already exists")
            remove = input("Do you want to remove it ? (y/n) ")
            if remove == "y":
                os.remove(self.filepath)
                print("BDD removed")
                # res = False
            else:
                print("BDD not removed.")
                res = True
        return res
    

    def write_database(self, N_weights = None, N_psfs = None , min_J=1, max_J=2):
        if not(self.existing_file()):
            print("Creating BDD "+self.name+"    ...")
            ncfile = Dataset(self.filepath,mode='w',format='NETCDF4') 
            print("BDD created !")
            # Initilisation of the BDD
            ZPSF = self.ZPSF
            ZPSF.size = self.size_psf

            if N_weights == None :
                max_J = len(self.wfe_budget)

            n_weights = N_weights ; n_psfs = N_psfs ; J = max_J ; mini_J = min_J

            J = max_J ; mini_J = min_J
            n_orders = max_J-min_J+1

            # Creating array of PSFs
            if N_weights != None: # Then we work with mono-order Zernike polynomials
                all_weights = np.zeros([J,n_weights,J])
                all_psfs = np.zeros([J,n_weights, self.size_psf, self.size_psf])
            else : # Then we work with multi-order Zernike polynomials
                all_weights = np.zeros([n_psfs,J])
                all_psfs = np.zeros([n_psfs, self.size_psf, self.size_psf])

            # print('\n\nPredictions:\nFile size' ,round(n_weights*J*(self.size_psf//128)**2*125e-6,5),'GB')
            # it_s = 2/5 # iterations per second
            # temps_total = it_s*J*n_weights
            # print('Computing time :',str(datetime.timedelta(seconds=temps_total)),'\n')

            print("Computation start-up...")
            if self.wfe_budget == None:
                wfe_budget = [1e-7]*(max_J-min_J+1)
            else:
                wfe_budget = self.wfe_budget
            


            calc_psf_name = self.calc_psf_name ; size_psf = self.size_psf ; wfe_budget = self.wfe_budget
            print('Generating random coefficients...')
            items = [(calc_psf_name , size_psf ,wfe_budget,generate_coefficients(wfe_budget)) for _ in range(N_psfs)]
            print('Generation done ! Computing PSFs...')
            # print(items[0])
            with Pool(cpu_count()-1) as pool :
                results = list(tqdm(pool.imap(starmap_func_star, items),total=N_psfs))

                for i,result in enumerate(results):
                    all_weights[i] , all_psfs[i] = result

                # results = pool.starmap(fixed_starmap_func, items)
                # # print(results.shape) # results is a list of tuples and not an array
                # # all_weights , all_psfs = zip(*results)
                # all_weights , all_psfs = np.array(results).T
                # # print(all_weights,all_psfs)
                print(all_weights.shape,all_psfs.shape)

            # for count,weights in enumerate(tqdm(range(N_psfs))):
            #     ZPSF.coefs = generate_coefficients(wfe_budget)
            #     psf = ZPSF.PSF()
            #     all_weights[count] = ZPSF.coefs[:J]
            #     all_psfs[count] = psf
            #     ZPSF.reset_coefs()

            print("Computation finished !")

            # Creating dimensions
            dim_J = ncfile.createDimension('n_orders', n_orders )     # number of orders of Zernike polynomials (given as j Noll index)
            dim_psfs = ncfile.createDimension('n_psfs', n_psfs)    # number of psfs for polyorder
            dim_maxJ = ncfile.createDimension('max_J', max_J )     # number of orders of Zernike polynomials (given as j Noll index)
            dim_weights = ncfile.createDimension('n_weights', n_weights)    # longitude axis
            dim_pic = ncfile.createDimension('size_pic', self.size_psf) # size of the picture
            dim_none = ncfile.createDimension('dim_none', None) # unlimited axis (can be appended to).

            # ncfile.title = 'PSF_DBW_test'
            ncfile.institution = 'CPPM'
            ncfile.source = 'Python'
            ncfile.computer = computer
            ncfile.min_J = str(mini_J)
            ncfile.max_J = str(max_J)
            ncfile.budget = str(wfe_budget)
            
            ncfile.pluri = 'poly' if 'poly' in self.name else 'mono'
            ncfile.imgsize = str(self.size_psf)

            # Writing metadata
            attrs = vars(ZPSF)
            parms = ncfile.createGroup('parameters')
            # print("Parameters of the PSF_DBW: ",attrs)
        
            for k,v in attrs.items():
                setattr(parms, k, v)

            # Creating variables
            if N_weights != None: # Then we work with mono-order Zernike polynomials
                var_weights = ncfile.createVariable('all_weights',np.float64,('max_J','n_weights', 'max_J')) 
                var_psfs = ncfile.createVariable('all_psfs',np.float64,('max_J','n_weights', 'size_pic', 'size_pic')) 
            else : # Then we work with multi-order Zernike polynomials
                var_weights = ncfile.createVariable('all_weights',np.float64,('n_psfs', 'max_J')) 
                var_psfs = ncfile.createVariable('all_psfs',np.float64,('n_psfs', 'size_pic', 'size_pic'))

            # Writing variables
            # print(all_weights.shape)
            var_weights[:] = all_weights
            var_psfs[:] = all_psfs
            ncfile.close()
        else : 
            print("Can't write in the BDD, it already exists.")
            exit()
    
    # def read_database(self):
    #     if self.name in os.listdir(self.path):
    #         ncfile = Dataset(self.filepath,mode='r') 
    #         all_weights = ncfile.variables['all_weights'][:]
    #         all_psfs = ncfile.variables['all_psfs'][:]
    #         ncfile.close()
    #         return all_weights, all_psfs
    #     else : 
    #         print("Can't read the BDD, it doesn't exist.")
    #         exit()

    # def display_database(self): # Display the BDD
    #     if self.name in os.listdir(self.path): # If the file exists we open and display it
    #         ncfile = xr.open_dataset(self.filepath,mode='r') 
    #         print(ncfile)
    #         # display(ncfile)
    #     else : 
    #         print("Can't read the BDD, it doesn't exist.")
    #         exit()

