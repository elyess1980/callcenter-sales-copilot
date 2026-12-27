#!/bin/sh
set -e

# The container can be read-only: only the data volume is writable.
python -m scripts.seed_db

exec "$@"
