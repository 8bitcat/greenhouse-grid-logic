#!/bin/bash
# Alla App Store-bilder: 2 språk × 2 ordningar × 3 storlekar, sex åt gången.  bash tools/butik.sh
cd "$(dirname "$0")/.."; mkdir -p tools/out/logg
for l in en sv; do for b in a b; do for s in iphone69 iphone65 ipad; do echo "$l $b $s"; done; done; done |
  xargs -P 6 -L 1 bash -c 'node tools/shot.mjs --lang $0 --butik $1 --size $2 > tools/out/logg/butik-$0-$1-$2.txt 2>&1 </dev/null && echo "OK $0 $1 $2" || { echo "FEL $0 $1 $2"; tail -4 tools/out/logg/butik-$0-$1-$2.txt; }'
