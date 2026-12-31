# only the new straps: it asks (the rest is kept from the run before)
B="$HOME/blender/blender -b --factory-startup -P ads/ask3d.py --"
LOOK=-.05,-.11,-.14,-.12,-.04,.06,.10,.06,.01,-.03,-.01 $B out/straps 32 67 0/1 $WHO 2>&1 | grep -E '##|Error|error|Traceback|File |line'
