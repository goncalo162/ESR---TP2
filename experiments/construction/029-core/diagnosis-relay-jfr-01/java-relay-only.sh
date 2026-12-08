#!/usr/bin/env bash
set -euo pipefail

java=/volume/ott/scenario1-20261203T170120Z/runtime/java21/bin/java
staging=${0%/tools/*}
argv=("$@")
if [[ ${argv[0]:-} == -cp &&
      ${argv[2]:-} == pt.uminho.esr.ott.app.OttApplication &&
      ${argv[3]:-} == --role &&
      ${argv[4]:-} == RELAY ]]; then
    [[ ${argv[1]} == "$staging/ott-streaming.jar" ]]
    [[ -d "$OTT_RELAY_JFR_OUTPUT" ]]
    test ! -e "$OTT_RELAY_JFR_OUTPUT/relay.jfr"
    argv[1]="$staging/ott-streaming-relay-jfr.jar"
    exec "$java" "-XX:StartFlightRecording=name=relay,settings=$staging/relay.jfc,maxsize=16m,dumponexit=true,filename=$OTT_RELAY_JFR_OUTPUT/relay.jfr" \
      -Dott.diagnostic.relay=true "${argv[@]}"
fi
exec "$java" "${argv[@]}"
