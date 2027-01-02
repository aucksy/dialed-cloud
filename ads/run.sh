# one part: the dials of its pictures, then the pictures.   PART, PARTS, LOOK (only these pictures)
set -o pipefail
python ads/brokedials.py out/dials 1440 $PART/$PARTS || exit 1
~/blender/blender -b --factory-startup -P ads/broke3d.py -- out/dials out/pictures ${SPP:-60} 100 $PART/$PARTS > log.txt 2>&1; grep -E '##|Error|error|Traceback|File |line' log.txt | awk 'NR % 12 == 1 || /rror|File|line/'
rm -rf out/dials out/ink*.png; ls out/pictures | wc -l; grep -q Traceback log.txt && exit 1 || exit 0
