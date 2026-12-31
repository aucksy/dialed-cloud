B="$HOME/blender/blender -b --factory-startup -P ads/love3d.py --"
export LOOK=20,185,345,440,606,690
python ads/lovedials.py out/dials 1080
$B out/dials out/pictures 20 67 2>&1 | grep -E '##|Error|error|Traceback|File |line'
