# try-out: a few straps, one moment of each face (at the snap and 7 pictures later)
B="$HOME/blender/blender -b --factory-startup -P ads/ask3d.py --"
LOOK=-0.34,0,.38,1 $B out/straps 24 50 0/1 control 2>&1 | grep -E '##|Error|error|Traceback|File |line'
LOOK=0,1 $B out/straps 24 50 0/1 collector,paddock,lanes,neon,daylight,badges,blueprint,fan,library 2>&1 | grep -E '##|Error|error|Traceback|File |line'
LOOK=0,56,70,90,140,150,196,206,252,262,275,308,314,325,350,378,406,434,520,770 python ads/askdials.py out/dials 1080
