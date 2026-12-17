"""Extract one LoMM model ABC from MODELS.REZ (reference/legends_of_mm, read with tools/mm9_import_discovery/extract_rez.py).
Usage: extract_lomm_model.py <name, e.g. SOLDIER> <out .abc>"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools' / 'mm9_import_discovery'))
import extract_rez  # noqa: E402

rez = REPO / 'reference' / 'legends_of_mm' / 'Data' / 'MODELS.REZ'
entry = next(e for e in extract_rez.read_rez_entries(rez)
             if e.path.upper().endswith('/' + sys.argv[1].upper()) and extract_rez.type_to_extension(e.resource_type) == 'abc')
with open(rez, 'rb') as f:
    f.seek(entry.offset)
    data = f.read(entry.size)
out = Path(sys.argv[2])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(data)
print('WROTE', out, len(data), entry.path)
