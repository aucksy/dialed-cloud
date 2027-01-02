# info_b2.sh <library|frontdesk|badges> <folder of the cloud pictures>: all steps from the cloud to forge/art (run it in the folder faces)
case $1 in
library) python -W ignore forge3d/info_take.py library $2 rest=no q.base=92; L=-148,70,87,222/-132,-78,-188,-90/80,152,-188,-88; python forge3d/info_tidy.py library shade=leftshade:$L shade=rightshade:$L shade=tailshade:98,175,15,86 shade=tipshade:105,180,15,86 above=cat:87.5 soft=tip:5 right=tail:122;;
frontdesk) python -W ignore forge3d/info_take.py frontdesk $2 rest=no q.base=92; python forge3d/info_tidy.py frontdesk near=22:6;;
badges) python -W ignore forge3d/info_take.py badges $2 rest=no q.base=98; python forge3d/info_tidy.py badges sharp=base0:70,3,1.6;;
esac
