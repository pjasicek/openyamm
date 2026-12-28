set -eu
g++ -O3 -shared -fPIC /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_spi1_rework_codex/scripts/raster.cpp -o /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/raster.so
python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts/guides.py
