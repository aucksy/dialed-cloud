# the full film, one part of ten: the faces of every picture (near ones big), then the straps in full size
B="$HOME/blender/blender -b --factory-startup -P ads/ask3d.py --"
python ads/askdials.py out/dials 1800 $PART/10
$B out/straps 72 100 $PART/10 2>&1 | grep -E '##|Error|error|Traceback|File |line'
