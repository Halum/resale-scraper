#!/usr/bin/env bash
# Cron entry point -- SSD, watch and iPad 7 hunts (Kleinanzeigen + Vinted), every 3 hours.
# Separate from run_all.sh because the other products run less often.
set -uo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi

# own warm session, so it never shares cookies with a klein/vinted run
export FLARESOLVERR_SESSION=3h

mkdir -p logs
LOG="logs/run-3h-$(date +%F-%H%M).log"
sleep $((RANDOM % 600))

FAILURES=()
{
  for product in ssd watch ipad7; do
    for platform in kleinanzeigen vinted; do
      echo "== $(date +%T) $product/$platform =="
      (cd "products/$product" && timeout -k 30 45m uv run python "$platform.py")
      rc=$?
      [ $rc -ne 0 ] && FAILURES+=("$product: $platform failed rc=$rc")
    done
  done
} >> "$LOG" 2>&1

if [ ${#FAILURES[@]} -gt 0 ]; then
  uv run python -c "
from common.notify import send_lines
import sys
send_lines(sys.argv[1:], header='<b>3-hourly scrape failures:</b>')
" "${FAILURES[@]}"
fi
echo "3h run complete, log: $LOG"
