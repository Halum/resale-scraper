#!/usr/bin/env bash
# Cron entry point -- Intel Mac and portable hard drive hunts (Kleinanzeigen + Vinted), every 4 hours.
set -uo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi

# One fixed FlareSolverr session per product, kept between runs (see
# common/fetch.py), so the balancer can spread products over its instances.
# Set per product in the loop below. Never destroyed here -- the janitor GCs it.

mkdir -p logs
LOG="logs/run-4h-$(date +%F-%H%M).log"
sleep $((RANDOM % 600))

FAILURES=()
{
  for product in intelmac hdd; do
    for platform in kleinanzeigen vinted; do
      session="${platform/kleinanzeigen/klein}-$product"
      echo "== $(date +%T) $product/$platform =="
      (cd "products/$product" && FLARESOLVERR_SESSION="$session" timeout -k 30 45m uv run python "$platform.py")
      rc=$?
      [ $rc -ne 0 ] && FAILURES+=("$product: $platform failed rc=$rc")
    done
  done
} >> "$LOG" 2>&1

if [ ${#FAILURES[@]} -gt 0 ]; then
  uv run python -c "
from common.notify import send_lines
import sys
send_lines(sys.argv[1:], header='<b>4-hourly scrape failures:</b>')
" "${FAILURES[@]}"
fi
echo "4h run complete, log: $LOG"
