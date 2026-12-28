# candidate.sh: the three finished GLBs of work/lod into ready/, with the change of the rows and checksums. ready/ holds level 0 only until the final review.
set -e
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra
cp --remove-destination $P/work/lod/body.glb $P/ready/mm6_natf.glb; cp --remove-destination $P/work/lod/blade.glb $P/ready/mm6_natf_blade_astra.glb; cp --remove-destination $P/work/lod/shield.glb $P/ready/mm6_natf_shield_astra.glb
python3 -c "import sys; sys.path.insert(0,'$P/scripts'); import tiers; tiers.rows()"
(cd $P/ready; sha256sum mm6_natf.glb mm6_natf_blade_astra.glb mm6_natf_shield_astra.glb actors_rows.patch > sha256.txt; sha256sum -c sha256.txt)
