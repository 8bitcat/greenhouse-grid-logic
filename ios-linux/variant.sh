# Varianten för bygget i WSL (kopierat från mobilfabriken/ios-linux, 2026-12-13). Greenhouse Grid Logic har bara en variant.
#   . ios-linux/variant.sh [greenhouse]     sätter VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
# APPNAMN = SwiftPM-produkten (körbara filen, modulen, ~/xt/<APPNAMN>, ~/xt/ut/<APPNAMN>.ipa).
# APPID = appens Apple ID i App Store Connect.
VARIANT=${1:-greenhouse}
case "$VARIANT" in
  greenhouse) APPNAMN=Greenhouse; BUNDLE=io.eightbitcat.greenhouse; APPID=6846836410; NAMN="Greenhouse Grid Logic"; SCHEMA=greenhouse ;;
  *) echo "okänd variant «$VARIANT» (greenhouse)" >&2; return 1 2>/dev/null || exit 1 ;;
esac
export VARIANT APPNAMN BUNDLE APPID NAMN SCHEMA
