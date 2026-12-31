# one part of six: the dials of its pictures, then the pictures
B="$HOME/blender/blender -b --factory-startup -P ads/love3d.py --"
python ads/lovedials.py out/dials 1080 $PART/6
$B out/dials out/pictures 20 67 $PART/6 2>&1 | grep -E '##|Error|error|Traceback|File |line' | awk 'NR % 20 == 1 || /rror/'
rm -rf out/dials
