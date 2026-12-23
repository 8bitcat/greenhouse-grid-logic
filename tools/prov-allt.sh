#!/bin/bash
# Alla prov uppdelade (del 1, 2, 4, 5 och 6 delar sparfil och måste köras i följd)
# i oberoende delar, åtta åt gången. Loggar i tools/out/logg.  bash tools/prov-allt.sh
cd "$(dirname "$0")/.."; mkdir -p tools/out/logg
{ echo "node tools/prov.mjs --del 0"
  for s in iphone mini ipad; do echo "node tools/prov.mjs --size $s --del 3"; done
  for s in iphone mini ipad; do for d in 1,2,4,5,6 7 8; do echo "node tools/prov.mjs --size $s --del $d"; done; done
  for p in "prov-kryss.mjs" "prov-12.mjs" "prov-dela.mjs" "i18n-koll.mjs" "i18n-sprak.mjs"; do echo "node tools/$p"; done
} | tr -d '\r' | xargs -P 8 -d '\n' -I{} bash -c 't=$SECONDS; n=$(echo "{}" | tr -cd "a-z0-9-"); {} > tools/out/logg/$n.txt 2>&1 </dev/null && echo "OK  {}  ${SECONDS}s" || echo "FEL {}  ${SECONDS}s  tools/out/logg/$n.txt"'
