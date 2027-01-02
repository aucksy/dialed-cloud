#!/bin/bash
# short looping films of the wow faces.   wowf.sh <pixels> <samples> <face>.<look>.<pictures in one loop>.<which: 0-24 or 0+8+16> ...
# FILM = 0..1 is the place in the loop; the scenes and wow_prep*.py read it. Without FILM they draw the still picture as always.
px=$1; spp=$2; shift 2; export QK=.6
declare -A N=([stillwater]=Still [nightpool]=Lido [metronome]=Tempo [deskfan]=Breeze [swing]=Swing [ballrun]=Railway [openchrono]=Daylight [giant]=Giant [sector]=Sector [highglass]=Dome [shutter]=Shutter)
for q in "$@"; do IFS=. read -r n l k w <<< "$q"; done_=
  case $w in *-*) L=$(seq ${w%-*} ${w#*-});; *) L=${w//+/ };; esac
  for i in $L; do
    export FILM=$(python3 -c "print($i / $k)")
    case $n in stillwater|nightpool|highglass|shutter) done_=;; esac          # their water, clouds and sea are pictures that move too
    [ -n "$done_" ] || python forge3d/wow_prep.py $n $l prep-$n; done_=1
    ~/blender/blender -b --factory-startup -P forge3d/wow.py -- $n $l prep-$n out/${N[$n]:-$n}.f$(printf %02d $i).png $px $spp 2>&1 | grep -E '##|Error|error|Traceback|File |line' || true
  done
done
