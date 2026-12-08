#!/usr/bin/env bash
set -euo pipefail

java=/volume/ott/scenario1-20261203T170120Z/runtime/java21/bin/java
staging=${0%/tools/*}
argv=("$@")
if [[ ${argv[0]:-} == -cp &&
      ${argv[2]:-} == pt.uminho.esr.ott.app.OttApplication &&
      ${argv[3]:-} == --role &&
      ${argv[4]:-} == SERVER ]]; then
    [[ ${argv[1]} == "$staging/ott-streaming.jar" ]]
    [[ -d "$OTT601_DIAGNOSTIC_OUTPUT" ]]
    test ! -e "$OTT601_DIAGNOSTIC_OUTPUT/source601.jfr"
    argv[1]="$staging/ott-streaming-source601-jfr.jar"
    exec "$java" "-XX:StartFlightRecording=name=source601,settings=$staging/source601.jfc,maxsize=16m,dumponexit=true,filename=$OTT601_DIAGNOSTIC_OUTPUT/source601.jfr" \
      -Dott.diagnostic.source601=true "${argv[@]}"
fi
exec "$java" "${argv[@]}"
