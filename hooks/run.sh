#!/bin/sh
# Find a Python that really runs: on Windows, python3 can be a store shortcut.
here=$(cd "$(dirname "$0")" && pwd)
for py in python3 python py; do
  if "$py" -c "" </dev/null >/dev/null 2>&1; then
    SAID_PYTHON=$py exec "$py" "$here/../skills/i-said-dont/scripts/said.py" hook
  fi
done
echo "i-said-dont: Python 3 was not found, so limits are not enforced" >&2
exit 1
