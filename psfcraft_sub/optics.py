import poppy


class NewtonianTelescopeAperture(poppy.CompoundAnalyticOptic):
    """
    Documentation for the NewtonianTelescopeAperture class, representing the Euclid telescope's primary mirror geometry. 
    The aperture features a primary circular mirror and a secondary mirror supported by three branches. 

    This class exclusively describes the pupil geometry and the support struts for the secondary mirror. 

    Warning: High sampling factors may significantly slow down PSF calculations. 

    The default configuration assigns values 0 and 1 for transmission. 
    Setting the parameter label_segments=True generates a map indicating the segment numbers and their respective locations.
    """

    def __init__(self, optical_system_version='1',
                 primary_radius=1.0,secondary_radius=0.1,
                 *args, **kwargs):
        self.primary_radius = primary_radius
        self.secondary_radius = secondary_radius
        self.primary_diameter = 2*primary_radius  # Diameter of the primary mirror
        self.secondary_diameter = 2*secondary_radius # Diameter of the secondary mirror

        poppy.CompoundAnalyticOptic.__init__(self, self.get_optical_system(optical_system_version=optical_system_version),
                                            name='NewtonianTelescopeAperture')
        
        
    def get_optical_system(self,optical_system_version = '1'):
        """
        Wrapper to return the optical system for a given version of the Euclid primary aperture.
        """
        return getattr(self, f'get_optical_compounds_v{optical_system_version}')()
    


    #NEED TO REPLACE WITH REAL VERSIONS OF NEWTONIAN TELESCOPES (MULTIPLE BRANCHES ETC)
    def get_optical_compounds_v1(self):
        '''
        Closest model, using that secondary area is 30% of primary area.
        Taking primary radius as 0.6m, then secondary radius is 0.199 m
        There is a doubt about the orientation of the secondary mirror. By default stars diffraction spikes are directed to the right with the angles attribute.
        '''
        orientation = 'right' # Used to flip the secondary mirror orientation
        angles = (15,135,255) if orientation=='left' else (360-15,360-135,360-255) 
        first = poppy.CircularAperture(radius=self.primary_radius,
                                # *args, **kwargs
                                )
        second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.secondary_radius,
                                    support_angle=angles, # clockwise starting from top 
                                    support_width=3*[0.018],
                                    # support_offset_x=[0.009, 0.042, -0.012],             
                                    # *args, **kwargs
                                    )
        return [first, second]
    
    # def get_optical_compounds_v1_2(self):
    #     '''
    #     Closest model, using that secondary area is 30% of primary area.
    #     Taking primary radius as 0.6m, then secondary radius is 0.199 m
    #     '''
    #     first = poppy.CircularAperture(radius=self.primary_radius)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=self.secondary_radius,
    #                                                 support_angle=(15, 255, 135), # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018],
    #                                                 support_offset_x=[0.009, 0.042, -0.012],
    #                                                 )
    #     return [first,second]
        
    # def get_optical_compounds_v2(self):
    #     '''
    #     Simple model using no offset for the secondary and three supports
    #     '''
    #     first = poppy.CircularAperture(radius=self.primary_radius) # pupil radius in meters
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.primary_radius, # secondary radius in meters
    #                                                 support_angle=(0, 240, 120), # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018],
    #                                                 )
    #     return [first,second]
    
    # def get_optical_compounds_v3(self):
    #     '''
    #     '''
    #     first = poppy.CircularAperture(radius=self.primary_radius)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=30e-2*self.primary_radius,
    #                                                 support_angle=(10, 250, 130), # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018],
    #                                                 support_offset_x=[0.12, 0., -0.],
    #                                                 support_offset_y=[0., -0.12, 0.12],
    #                                                 )
    #     return [first,second]
    
    
    
    # def get_optical_compounds_v4(self):
    #     '''
    #     Version corresponding to documentation proportions (LAM doc)
    #     '''
    #     first = poppy.CircularAperture(radius=self.primary_radius)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=30e-2*self.primary_radius,
    #                                                 support_angle=(15, 255, 135), # clockwise starting from top 
    #                                                 support_width=[0.03*0.6, 0.03*0.6, 0.03*0.6],
    #                                                 support_offset_x=[0.015*0.6, 0.07*0.6, -0.02*0.6],
    #                                                 )
    #     return [first,second]
    

    # def get_optical_compounds_v5(self):
    #     '''
    #     Secondary radius is 11% of primary radius
    #     '''
    #     first = poppy.CircularAperture(radius=self.primary_radius)
    #     second = poppy.AsymmetricSecondaryObscuration(secondary_radius=11e-2*self.primary_radius,
    #                                                 # secondary_radius=0.3*u.m,
    #                                                 support_angle=(0, 240, 120), # clockwise starting from top 
    #                                                 support_width=[0.018, 0.018, 0.018],
    #                                                 support_offset_x=[-0.062, 0., 0.03],
    #                                                 support_offset_y=[-0.0, 0.063, -0.051],
    #                                                 )
    #     return [first,second]