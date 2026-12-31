#!/bin/bash
# one face of the night of 30 December.   info.sh <pixels> <samples> <face>.<look> <shot> ...   (shots: see info.py)
px=$1; spp=$2; n=${3%.*}; l=${3#*.}; shift 3; mkdir -p prep out
[ -f forge3d/info_${n}_prep.py ] && python forge3d/info_${n}_prep.py $l prep
~/blender/blender -b --factory-startup -P forge3d/info.py -- $n $l $px $spp out "$@" 2>&1 | grep -E '##|Error|error|Traceback|File |line' || true
