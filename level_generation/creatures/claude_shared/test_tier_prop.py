"""A rigid prop must never inherit body influences beyond the fourth joint."""
import unittest
from types import SimpleNamespace

import numpy as np

from tier_prop import append_part


class RigidPart(unittest.TestCase):
    def test_second_joint_set(self):
        names = ('POSITION', 'JOINTS_0', 'WEIGHTS_0', 'JOINTS_1', 'WEIGHTS_1', 'COLOR_0')
        body = {'attributes': dict(zip(names, range(len(names)))), 'indices': len(names),
                'extensions': {'KHR_materials_variants': {'mappings': [{'material': 0, 'variants': [0]}]}}}
        parts = [body]
        data = {3: np.full((3, 4), 5), 4: np.full((3, 4), .005), 5: np.arange(12).reshape(3, 4)}
        g = SimpleNamespace(doc={'meshes': [{'primitives': parts}], 'accessors': [{} for _ in range(7)]},
                            accessor=data.__getitem__, set_accessor=data.__setitem__)
        positions = np.eye(3)
        i = append_part(g, 0, 0, positions, positions, positions[:, :2], [[0, 1, 2]], [1, 2, 0], 9, {0: 0})
        prop = {k: data[v] for k, v in parts[i]['attributes'].items()}
        np.testing.assert_array_equal(prop['JOINTS_0'], [[9, 0, 0, 0]] * 3)
        np.testing.assert_array_equal(prop['WEIGHTS_0'], [[1, 0, 0, 0]] * 3)
        np.testing.assert_array_equal(prop['WEIGHTS_1'], 0)
        np.testing.assert_array_equal(prop['JOINTS_1'], 0)
        np.testing.assert_array_equal(prop['COLOR_0'], data[5][[1, 2, 0]])


if __name__ == '__main__':
    unittest.main()
