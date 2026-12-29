# new.sh <film> [long]  -> creates a film folder with the engine, linked meshes, aud/ and out/.  "long" = horizontal 16:9
K=$(cd "$(dirname "$0")" && pwd); d=$K/../$1; mkdir -p $d/aud $d/out; cp $K/base/*.py $K/base/r $d/; ln -sfn $K/base/mesh $d/mesh
[ "$2" = long ] && touch $d/LONG; echo "created $d $([ -f $d/LONG ] && echo '16:9 long' || echo '9:16 short')"
