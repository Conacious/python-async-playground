#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"

if [ "$#" -lt 1 ]; then
  echo "Usage: $0 URL [URL ...]"
  exit 1
fi

# Turn args into JSON array: "url1","url2",...
urls_json=$(printf '"%s",' "$@" | sed 's/,$//')

echo "Calling /fetch on: $*"
echo

curl -sS -X POST "${BASE_URL}/fetch" \
  -H "Content-Type: application/json" \
  -d "{
    \"urls\": [${urls_json}],
    \"timeout\": 5.0,
    \"max_concurrent\": 5,
    \"global_timeout\": 4.0
  }" \
  | ${JQ:-jq .}
