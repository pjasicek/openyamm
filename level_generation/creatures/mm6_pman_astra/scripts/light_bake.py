"""Reproject from Stage 5 LOD0 on the new distant charts, keeping its original colour tiers."""
import sys
from light import folder, shared
sys.path.insert(0,str(shared))
from far_maps import balance
import apply_bake
folder=folder/sys.argv[1]
source=folder/'shadow.glb'
balanced=balance(folder,source,folder/'means.json')
sys.argv=['apply_bake.py',str(source),'Peasant',str(balanced),str(folder/'peasant.glb'),'2,3']
apply_bake.main()
