"""GDB read-only probe for ModelInstanceSystem::sampleBlended, Linux x86-64 System V argument layout."""
import gdb
import os
import struct
import json
import csv
from pathlib import Path
dest=Path(os.environ['A6_CAPTURE_DIR'])
stream=(dest/'engine-poses.csv').open('w',newline='')
rows=csv.writer(stream)
rows.writerow(['handle','clip','clip_s','dt','lod_step','x','y','z','qx','qy','qz','qw','sx','sy','sz'])
class Pose(gdb.Breakpoint):
    def stop(self):
        inferior=gdb.selected_inferior()
        p=int(gdb.parse_and_eval('$rcx'))
        transform=struct.unpack('<10f',inferior.read_memory(p,40))
        if abs(transform[-1])>60 and 1800<transform[0]<6500 and 3700<transform[1]<4800:
            rows.writerow([int(gdb.parse_and_eval('$rsi')),int(gdb.parse_and_eval('$edx')),
                           *[float(gdb.parse_and_eval('$xmm%d.v4_float[0]'%n)) for n in (0,1,3)],*transform])
        return False
class Recording(gdb.Breakpoint):
    def stop(self):
        inferior=gdb.selected_inferior()
        (dest/'process.json').write_text(json.dumps(dict(pid=inferior.pid, binary=os.readlink('/proc/%d/exe'%inferior.pid))))
        sample.enabled=True
        return False
sample=Pose('*_ZN8OpenYAMM6Engine19ModelInstanceSystem13sampleBlendedENS0_19ModelInstanceHandleEjfRKNS0_14ModelTransformEffRKNS0_19ModelAnimationLayerEbf',internal=True)
sample.enabled=False
record=Recording('*_ZN8OpenYAMM4Game12VideoCapture5startERKNSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEjRS7_',internal=True)
gdb.events.exited.connect(lambda _:stream.flush())
