"""Lists Summoner art under assets_dev that is a byte-identical copy of another file (a stand-in left over).

Candidates: every file whose path names the Summoner or Summoning (summon*, sbsm*, stsm*, smn*) and every file the
Summoner layer folder holds. Each is hashed and matched against every other file under assets_dev of the same suffix.
"""
import hashlib
import os
import re
import sys

ROOT = '/home/pjasicek/github/OpenYAMM/assets_dev'
NAME = re.compile(r'(summon|sbsm|stsm|^smn|conjur|archsum|_pet_|buttonpet|talent_(pack_leader|mark_prey|feeding_frenzy|'
                  r'bloodied_pact|swift_return|kinship|iron_hide|twin_bond|last_stand))', re.IGNORECASE)
SUFFIXES = {'.png', '.bmp', '.tga', '.dds', '.jpg', '.webp', '.wav', '.ogg', '.mp3', '.glb'}


def digest(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    byHash = {}
    candidates = []
    for dirPath, _, files in os.walk(ROOT):
        for name in files:
            suffix = os.path.splitext(name)[1].lower()
            if suffix not in SUFFIXES:
                continue
            path = os.path.join(dirPath, name)
            byHash.setdefault(digest(path), []).append(path)
            if NAME.search(name) or '/layers/summoner/' in path or '/summon' in path.lower():
                candidates.append(path)
    print(f'{len(candidates)} Summoner-named art files')
    leftovers = 0
    for path in sorted(candidates):
        same = [p for p in byHash[digest(path)] if p != path and not NAME.search(os.path.basename(p))]
        if same:
            leftovers += 1
            print(os.path.relpath(path, ROOT), '==', ', '.join(os.path.relpath(p, ROOT) for p in same[:4]))
    print(f'{leftovers} copies of non-Summoner files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
