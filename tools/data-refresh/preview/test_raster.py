"""One-pixel regression cases for the static preview renderer. No game assets needed."""
import unittest

import numpy as np
from render_static import lib


def pixel(front_alpha, *, flags=0, mode=1, reverse=False):
    # Front layer is red. The opaque blue layer behind it must stay hidden.
    layers = [(1, [255, 0, 0, front_alpha], mode, flags), (0, [0, 0, 255, 255], 0, 0)]
    rgba = np.zeros(4, np.float32)
    depth = np.array([-100], np.float32)
    normals = np.zeros(9, np.float32)
    faces = np.array([0, 1, 2], np.uint32)
    uv = np.zeros(6, np.float32)
    tint = np.ones(3, np.float32)
    for z, color, blend, options in layers[::-1] if reverse else layers:
        vertices = np.array([0, 0, z, 2, 0, z, 0, 2, z], np.float32)
        texture = np.array(color, np.uint8)
        lib.draw_rgba(1, 1, vertices.ctypes.data, normals.ctypes.data, faces.ctypes.data, 1,
                      uv.ctypes.data, texture.ctypes.data, 1, 1, blend, 1, tint.ctypes.data,
                      options | 17, 0, rgba.ctypes.data, depth.ctypes.data)
    return rgba.tolist()


class CoverageTests(unittest.TestCase):
    def test_nearly_opaque_cutout_wins_in_either_order(self):
        for alpha in (192, 236, 254, 255):
            for reverse in (False, True):
                self.assertEqual(pixel(alpha, reverse=reverse), [1, 0, 0, 1])

    def test_real_holes_and_depth_opt_out(self):
        for alpha in (0, 191):
            self.assertEqual(pixel(alpha), [0, 0, 1, 1])
        self.assertEqual(pixel(254, flags=128), [0, 0, 1, 1])
        self.assertEqual(pixel(254, flags=0x10000), [0, 0, 1, 1])  # C08 reproduction

    def test_blended_materials_keep_fractional_coverage(self):
        np.testing.assert_allclose(pixel(128, mode=2, reverse=True), [128/255, 0, 127/255, 1])


if __name__ == '__main__':
    unittest.main()
