# one part: the dials of its pictures, then the pictures.   PART, PARTS, LOOK (only these seconds), SPP (samples), PCT (size in % of 1080 x 1920)
set -o pipefail
[ -f maps/saturn.jpg ] || python ads/saturn_picture.py maps/saturn.jpg || exit 1
python ads/wheredials.py out/dials ${PCT:-67} $PART/$PARTS || exit 1
~/blender/blender -b --factory-startup -P ads/where3d.py -- out/dials out/pictures ${SPP:-24} ${PCT:-67} $PART/$PARTS > log.txt 2>&1; grep -E '##|Error|error|Traceback|File |line' log.txt | awk 'NR % 8 == 1 || /rror|File|line|place/'
rm -rf out/dials; ls out/pictures | wc -l; grep -q Traceback log.txt && exit 1 || exit 0
