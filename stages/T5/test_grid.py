import unittest

import numpy as np

from grid import ScanGrid, planar_rotation


class ScanGridTests(unittest.TestCase):
    def test_rays_mark_only_observed_cells(self):
        grid = ScanGrid(size=100, resolution=0.1)
        grid.update([0.0, 0.0], np.array([[3.0, 0.0], [0.0, 3.0]]), [True, False])
        occupancy = grid.occupancy()
        self.assertEqual(occupancy[50, 80], 100)
        self.assertEqual(occupancy[80, 50], 0)
        self.assertEqual(occupancy[50, 90], -1)

    def test_returns_can_clear_old_obstacles(self):
        grid = ScanGrid(size=100, resolution=0.1)
        grid.update([0.0, 0.0], np.array([[1.0, 0.0]]), [True])
        for _ in range(6):
            grid.update([0.0, 0.0], np.array([[2.0, 0.0]]), [False])
        self.assertEqual(grid.occupancy()[50, 60], 0)

    def test_planar_rotation_preserves_lengths(self):
        transform = planar_rotation(np.pi / 2)
        np.testing.assert_allclose(transform @ [1, 0], [0, 1], atol=1e-10)
        np.testing.assert_allclose(transform.T @ transform, np.eye(2), atol=1e-10)


if __name__ == "__main__":
    unittest.main()
