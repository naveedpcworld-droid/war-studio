#!/bin/bash
# ego_run.sh ids outdir sb max [batch] [delay_ms]
sed -e "s#__IDS__#$1#" -e "s#__OUT__#$2#" -e "s#__SB__#$3#" -e "s#__MAX__#$4#" -e "s#__BATCH__#${5:-8}#g" -e "s#__DELAY__#${6:-2500}#" "$(dirname "$0")/ego_detail.mjs" | ego-browser nodejs
