# one part of four: the straps (small: 67 percent) and the faces of every picture
B="$HOME/blender/blender -b --factory-startup -P ads/ask3d.py --"
python ads/askdials.py out/dials 1080 $PART/4
$B out/straps 32 67 $PART/4 2>&1 | grep -E '##|Error|error|Traceback|File |line'
