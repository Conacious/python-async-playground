#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 JOB_ID"
  exit 1
fi

job_id="$1"

echo "Checking status for job: ${job_id}"
echo

curl -sS "${BASE_URL}/jobs/${job_id}" | ${JQ:-jq .}
