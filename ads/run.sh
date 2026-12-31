B="$HOME/blender/blender -b --factory-startup -P ads/love3d.py --"
export LOOK=20,125,185,255,320,345,400,480,545,590,606,690,800,870
python ads/lovedials.py out/dials 1080
$B out/dials out/pictures 48 50 2>&1 | grep -E '##|Error|error|Traceback|File |line'
