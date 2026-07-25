#!/usr/bin/env bash
# One command. No install, no API key, no network.
#   ./run.sh          offline demo
#   ./run.sh --test   run the test suite
set -euo pipefail
cd "$(dirname "$0")"
if [ "${1:-}" = "--test" ]; then exec python3 -m unittest discover -s tests -v; fi
exec python3 -m src.demo "$@"
