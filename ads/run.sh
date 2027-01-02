# one part: the dials of its pictures, then the pictures.   PART, PARTS, LOOK (only these seconds), SPP (samples), PCT (size in % of 1080 x 1920)
set -o pipefail
python ads/catdials.py out/dials ${PCT:-67} $PART/$PARTS || exit 1
~/blender/blender -b --factory-startup -P ads/cat3d.py -- out/dials out/pictures ${SPP:-24} ${PCT:-67} $PART/$PARTS > log.txt 2>&1; grep -E '##|Error|error|Traceback|File |line' log.txt | awk 'NR % 8 == 1 || /rror|File|line/'
rm -rf out/dials; ls out/pictures | wc -l; grep -q Traceback log.txt && exit 1 || exit 0
