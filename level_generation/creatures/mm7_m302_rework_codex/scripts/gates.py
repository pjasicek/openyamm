"""Use the shared strict implementation; the supplemental sweep also refines every interval."""
from pathlib import Path
import importlib.util,runpy,sys
runner=Path(__file__).resolve().parents[2]/'claude_shared/gates/run_gates.py'
if '--all-frames' in sys.argv:
    sys.argv.remove('--all-frames')
    spec=importlib.util.spec_from_file_location('dwarf_shared_gates',runner)
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    evaluate=module.mesh_sample
    def every_interval(*args,**kwargs):
        evaluate(*args,**kwargs)
        return True
    module.mesh_sample=every_interval
    module.main()
else:
    runpy.run_path(str(runner),run_name='__main__')
