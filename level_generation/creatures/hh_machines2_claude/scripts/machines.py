"""Model registry of hh_machines2_claude (no bpy import: used by Blender and plain Python scripts)."""
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
# key: source blend, mesh object, armature, runtime stem, glow-copy material suffixes (layout copies the UVs of their
# visible twin), AO reach (m)
MODELS = {
    'siege': dict(blend='hes_sentinel.blend', mesh='Sentinel', rig='SentinelRig', stem='hh_siege_turret',
                  copies=(), reach=0.038),
    'column': dict(blend='hes_capacitor_column.blend', mesh='CapacitorCell', rig='Rig', stem='hh_capacitor_column',
                   copies=('_Dark',), reach=0.05),
    'conduit': dict(blend='hes_throne_conduit.blend', mesh='ThroneConduit', rig='Rig', stem='hh_throne_conduit',
                    copies=('_Dark',), reach=0.06),
    'cannon': dict(blend='hes_test_emplacement.blend', mesh='TestEmplacement', rig='Rig', stem='hh_great_cannon',
                   copies=('_Dark', '_Hot'), reach=0.05),
    'bulwark': dict(blend='hes_bulwark.blend', mesh='Bulwark', rig='BulwarkRig', stem='hh_bulwark', copies=(),
                    reach=0.045),
}
