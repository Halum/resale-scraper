#!/usr/bin/env bash
# Cron entry point -- SSD hunt only (Kleinanzeigen + Vinted), every 3 hours.
# Separate from run_all.sh because the other products run less often.
set -uo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi

# own warm session, so it never shares cookies with a klein/vinted run
export FLARESOLVERR_SESSION=ssd

mkdir -p logs
LOG="logs/run-ssd-$(date +%F-%H%M).log"
sleep $((RANDOM % 600))

FAILURES=()
{
  for platform in kleinanzeigen vinted; do
    echo "== $(date +%T) ssd/$platform =="
    (cd products/ssd && timeout -k 30 45m uv run python "$platform.py")
    rc=$?
    [ $rc -ne 0 ] && FAILURES+=("ssd: $platform failed rc=$rc")
  done
} >> "$LOG" 2>&1

if [ ${#FAILURES[@]} -gt 0 ]; then
  uv run python -c "
from common.notify import send_lines
import sys
send_lines(sys.argv[1:], header='<b>SSD scrape failures:</b>')
" "${FAILURES[@]}"
fi
echo "ssd run complete, log: $LOG"
