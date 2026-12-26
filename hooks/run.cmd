:; # Starts adapt.py with a Python 3 that really runs. sh reads the lines that begin with ":;", cmd.exe reads the rest.
:; here=$(cd "$(dirname "$0")" && pwd)
:; for py in python3 python py; do
:;   if "$py" -c "import sys; sys.exit(sys.version_info[0] != 3)" </dev/null >/dev/null 2>&1; then
:;     AGENT_PYTHON=$py exec "$py" "$here/adapt.py" "$@"
:;   fi
:; done
:; echo "untouch: Python 3 was not found, so limits are not enforced" >&2
:; [ $# -eq 0 ] && exit 1
:; exit 0
@echo off
setlocal
set "AGENT_PYTHON="
for %%p in (py python python3) do if not defined AGENT_PYTHON %%p -c "import sys; sys.exit(sys.version_info[0] != 3)" <nul >nul 2>&1 && set "AGENT_PYTHON=%%p"
if not defined AGENT_PYTHON (
  echo untouch: Python 3 was not found, so limits are not enforced>&2
  if "%~1"=="" exit /b 1
  exit /b 0
)
%AGENT_PYTHON% "%~dp0adapt.py" %*
exit /b %ERRORLEVEL%
