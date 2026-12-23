#!/bin/bash
# Bygg valda delar och granska: tools/granska.sh "a:bg a:title c" "scen1,scen2" ark-bredd
cd "$(dirname "$0")/.."
for d in $1; do case $d in a:*) A="$A ${d#a:}";; b) B=1;; c) C=1;; esac; done
[ -n "$A" ] && python tools/pix/a/build.py $A </dev/null &
[ -n "$B" ] && (python tools/pix/b/build.py </dev/null && python tools/pix/b/nytt12.py </dev/null) &
[ -n "$C" ] && (python tools/pix/c/build.py </dev/null && python tools/pix/c/logo_plant.py --skriv </dev/null) &
wait
node tools/omritning.mjs efter --only $2 </dev/null
