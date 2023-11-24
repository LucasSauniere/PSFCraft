import tkinter as tk
from tkinter import ttk
from psf_generator import PSF_Generator

class PSFGeneratorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PSF Generator")

        # Define variables for input fields
        self.optics_name_var = tk.StringVar(value='Euclid')
        self.optics_version_var = tk.StringVar(value='v1')
        self.size_psf_var = tk.IntVar(value=32)
        self.N_psfs_var = tk.IntVar(value=100)
        self.wfe_budget_var = tk.StringVar(value='0 100 100 50 50 50')
        self.source_var = tk.StringVar(value='2e-6')
        self.filter_var = tk.StringVar(value=None)
        self.sampling_wl_var = tk.StringVar(value=None)

        # Create input fields and labels
        ttk.Label(root, text="Optics Name:").grid(row=0, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.optics_name_var).grid(row=0, column=1, pady=5)

        ttk.Label(root, text="Optics Version:").grid(row=1, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.optics_version_var).grid(row=1, column=1, pady=5)

        ttk.Label(root, text="Size of PSFs:").grid(row=2, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.size_psf_var).grid(row=2, column=1, pady=5)

        ttk.Label(root, text="Number of PSFs:").grid(row=3, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.N_psfs_var).grid(row=3, column=1, pady=5)

        ttk.Label(root, text="WFE Budget:").grid(row=4, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.wfe_budget_var).grid(row=4, column=1, pady=5)

        ttk.Label(root, text="Source:").grid(row=5, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.source_var).grid(row=5, column=1, pady=5)

        ttk.Label(root, text="Filter:").grid(row=6, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.filter_var).grid(row=6, column=1, pady=5)

        ttk.Label(root, text="Sampling Wavelength:").grid(row=7, column=0, sticky='w')
        ttk.Entry(root, textvariable=self.sampling_wl_var).grid(row=7, column=1, pady=5)

        # Create button to generate PSFs
        ttk.Button(root, text="Generate PSFs", command=self.generate_psfs).grid(row=8, column=0, columnspan=2, pady=10)

    def generate_psfs(self):
        # Get values from input fields
        optics_name = self.optics_name_var.get()
        optics_version = self.optics_version_var.get()
        size_psf = self.size_psf_var.get()
        N_psfs = self.N_psfs_var.get()
        wfe_budget = list(map(float, self.wfe_budget_var.get().split()))
        source = self.source_var.get()
        filter_option = self.filter_var.get()
        sampling_wl = self.sampling_wl_var.get()

        # Instantiate PSF_Generator
        psf_generator = PSF_Generator(
            optics_name=optics_name,
            optics_version=optics_version,
            size_psf=size_psf,
            N_psfs=N_psfs,
            wfe_budget=wfe_budget,
            source=source,
            filter=filter_option,
            sampling_wl=sampling_wl
        )

        # Generate and save PSFs
        # psf_generator.write_database_hdf()

# Create the main application window
root = tk.Tk()
app = PSFGeneratorGUI(root)
root.mainloop()
