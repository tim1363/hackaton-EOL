import math

import numpy as np


class ScanGrid:
    def __init__(self, size=1200, resolution=0.05):
        self.resolution = resolution
        self.origin = -(size * resolution) / 2
        self.evidence = np.zeros((size, size), dtype=np.int8)

    def update(self, start, endpoints, hit):
        endpoints = np.asarray(endpoints)
        start = np.asarray(start)
        vectors = endpoints - start
        lengths = np.linalg.norm(vectors, axis=1)
        if not len(lengths):
            return
        steps = np.maximum(1, np.ceil(lengths / self.resolution).astype(int))
        sample = np.arange(steps.max() + 1)
        limit = steps - np.where(hit, 3, 0)
        ratio = sample[None, :] / steps[:, None]
        free = (start + vectors[:, None, :] * ratio[:, :, None])[sample[None, :] <= limit[:, None]]
        free_indices = self.indices(free)
        hit_indices = self.indices(endpoints[np.asarray(hit, dtype=bool)])
        values = self.evidence.ravel()
        values[free_indices] = np.maximum(values[free_indices] - 1, -6)
        values[hit_indices] = np.minimum(values[hit_indices] + 4, 12)

    def indices(self, points):
        limit = self.evidence.shape[0]
        cells = np.floor((points - self.origin) / self.resolution).astype(np.int32)
        cells = cells[((cells >= 0) & (cells < limit)).all(axis=1)]
        return np.unique(cells[:, 1] * limit + cells[:, 0])

    def occupancy(self):
        return np.where(self.evidence >= 3, 100, np.where(self.evidence <= -1, 0, -1)).astype(np.int8)


def planar_rotation(yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, -s], [s, c]])
