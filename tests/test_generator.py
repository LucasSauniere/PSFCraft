import unittest
import os
import h5py
import numpy as np
from multiprocessing import Pool, cpu_count
from tqdm import tqdm
from psfcraft_draft.psf_generator import PSFGenerator

class TestPSFGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = PSFGenerator()  # Replace with the actual class name

    def tearDown(self):
        # Clean up any created files
        if os.path.exists("test_psfs.npz"):
            os.remove("test_psfs.npz")

    def test_write_database_hdf(self):
        # Set up test data
        self.generator.N_psfs = 10
        self.generator.size_psf = 64
        self.generator.max_J = 5
        self.generator.n_orders = 10
        self.generator.n_psfs = 10
        self.generator.n_weights = 5
        self.generator.wfe_budget = 0.1
        self.generator.chromatism = 'poly'
        self.generator.sampling_wl = [500, 550, 600]
        self.generator.spectral_types = [1, 2, 3]
        self.generator.source_wavelength = 550

        # Call the method
        self.generator.write_database_hdf()

        # Check if the file was created
        self.assertTrue(os.path.exists("test_psfs.npz"))

        # Check the content of the file
        with h5py.File("test_psfs.npz", "r") as hf:
            # Check metadata group
            metadata_group = hf["METADATA"]
            self.assertEqual(metadata_group["size_psf"][()], self.generator.size_psf)
            self.assertEqual(metadata_group["n_orders"][()], self.generator.n_orders)
            self.assertEqual(metadata_group["n_psfs"][()], self.generator.n_psfs)
            self.assertEqual(metadata_group["max_J"][()], self.generator.max_J)
            self.assertEqual(metadata_group["n_weights"][()], self.generator.n_weights)
            self.assertEqual(metadata_group["wfe_budget"][()], self.generator.wfe_budget)
            self.assertEqual(metadata_group["sampling_wl"][()], self.generator.sampling_wl)
            self.assertEqual(metadata_group["spectral_types"][()], self.generator.spectral_types)
            self.assertEqual(metadata_group["wavelength"][()], self.generator.source_wavelength)

            # Check data group
            data_group = hf["DATA"]
            self.assertEqual(data_group["all_psfs"].shape, (self.generator.N_psfs, self.generator.size_psf, self.generator.size_psf))
            self.assertEqual(data_group["all_weights"].shape, (self.generator.N_psfs, self.generator.max_J))

            # Check unitary group
            unitary_group = hf["UNITARY"]
            self.assertEqual(unitary_group["sampling_wl"][()], self.generator.sampling_wl)
            self.assertEqual(unitary_group["spectral_types"][()], self.generator.spectral_types)

if __name__ == "__main__":
    unittest.main()