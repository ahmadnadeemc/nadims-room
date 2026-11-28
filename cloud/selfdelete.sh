#!/bin/sh
# Runs on the rented Pod: deletes that Pod after N seconds (default 1800), using the key Runpod puts in the Pod.
# Start detached: setsid nohup sh selfdelete.sh 1800 >/tmp/timer.log 2>&1 </dev/null &
sleep "${1:-1800}"
code=$(curl -s -m 30 -o /tmp/del.txt -w "%{http_code}" -X DELETE -H "Authorization: Bearer $RUNPOD_API_KEY" "https://api.runpod.io/v2/pods/$RUNPOD_POD_ID")
echo "$(date -u) delete -> $code"
