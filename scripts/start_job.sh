#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 URL [URL ...]"
  exit 1
fi

urls_json=$(printf '"%s",' "$@" | sed 's/,$//')

echo "Creating job for: $*"
echo

response=$(curl -sS -X POST "${BASE_URL}/jobs" \
  -H "Content-Type: application/json" \
  -d "{
    \"urls\": [${urls_json}],
    \"timeout\": 5.0,
    \"max_concurrent\": 5,
    \"global_timeout\": 10.0
  }")

echo "Raw response:"
echo "$response" | ${JQ:-jq .} || echo "$response"

# Extract job id using jq if available
if command -v jq >/dev/null 2>&1; then
  job_id=$(echo "$response" | jq -r '.id')
  echo
  echo "Job ID: $job_id"
  echo "To check status: ./scripts/check_job.sh ${job_id}"
fi
