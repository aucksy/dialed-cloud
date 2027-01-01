# only the near watches, three times as fine; all other pictures are kept from run 53162271226
B="$HOME/blender/blender -b --factory-startup -P ads/ask3d.py --"
BIG=3 $B out/straps 72 100 $PART/7 2>&1 | grep -E '##|Error|error|Traceback|File |line'; ls out/straps
