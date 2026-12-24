# outfit_view.sh <name> <tier> [opts] specs: a Blender board of the torn costume -> work/outfit/<name>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; n=$1; shift; mkdir -p $P/work/outfit/v
MAPS=work/outfit/maps GLB=$P/work/outfit/lod0.glb bash $P/scripts/vw.sh $P/work/outfit/v/$n.png "$@"
