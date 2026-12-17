"""Load MPFB2 headless in the current snap Blender.
MPFB is installed as a Blender 5.2 user extension (~/.config/blender/5.2/extensions/blender_org/mpfb, user data in
../.user/blender_org/mpfb). Since the snap moved to Blender 5.3 (2026-12-08) that repo is not scanned, so
`addon_utils.enable("bl_ext.blender_org.mpfb")` fails with "No module named". This helper, called after any factory
reset, puts the 5.2 repo directory on the bl_ext.blender_org package path, points MPFB's user directory at its 5.2
user data (where the extracted system assets and its logs already live) and registers the extension.
Returns HumanService."""
import importlib
import os
import sys
import types

import addon_utils
import bpy

PKG = 'bl_ext.blender_org.mpfb'
REPO52 = os.path.expanduser('~/.config/blender/5.2/extensions/blender_org')
USER52 = os.path.expanduser('~/.config/blender/5.2/extensions/.user/blender_org/mpfb')


def load():
    try:
        importlib.import_module(PKG)
        native = True
    except ModuleNotFoundError:
        native = False
    if not native:
        import bl_ext
        name = 'bl_ext.blender_org'
        if name in sys.modules:
            if REPO52 not in list(sys.modules[name].__path__):
                sys.modules[name].__path__.append(REPO52)
        else:
            m = types.ModuleType(name)
            m.__path__ = [REPO52]
            m.__package__ = name
            sys.modules[name] = m
            setattr(bl_ext, 'blender_org', m)
        orig = bpy.utils.extension_path_user

        def extension_path_user(package, path='', create=False):
            if package == PKG:
                return os.path.join(USER52, path) if path else USER52
            return orig(package, path=path, create=create)

        bpy.utils.extension_path_user = extension_path_user
        importlib.import_module(PKG)
    mod = sys.modules[PKG]
    if native:
        addon_utils.enable(PKG, default_set=True)
    else:
        # MPFB reads its preferences while registering: the add-on entry must exist first (addon_utils' own
        # _addon_ensure does the same)
        addons = bpy.context.preferences.addons
        if addons.get(PKG) is None:
            addons.new().module = PKG
        mod.register()
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    print('MPFBLOAD', 'native' if native else 'from the 5.2 user extension', bpy.app.version_string)
    return HumanService
