#!/usr/bin/env bash
# Everything that must pass before a change counts as done; exit 0 only if all of it did.
# There is no build step: what is checked here is what gets served.
# PYTHON (with Playwright) and CHROMIUM override the lookup below. Nothing is skipped if they are missing.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PYTHONDONTWRITEBYTECODE=1

finish() {
  local code=$?
  [ "$code" -eq 0 ] || echo "verify: FAIL (exit $code)" >&2
}
trap finish EXIT
die() { echo "verify: $*" >&2; exit 2; }
step() { printf '\n== %s\n' "$1"; shift; "$@"; }

command -v git >/dev/null || die "git is missing"
command -v python3 >/dev/null || die "python3 is missing"

if [ -n "${PYTHON:-}" ]; then
  python=("$PYTHON")
elif python3 -c 'import playwright' 2>/dev/null; then
  python=(python3)
elif command -v uv >/dev/null; then
  python=(uv run --quiet --no-project --python '>=3.10' --with playwright==1.66.1 python)
else
  die "Playwright is missing: set PYTHON or install uv"
fi

if [ -z "${CHROMIUM:-}" ]; then
  for candidate in /usr/bin/chromium /usr/bin/google-chrome \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "$HOME"/.agent-browser/browsers/chrome-*/"Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"; do
    if [ -x "$candidate" ]; then CHROMIUM=$candidate; break; fi
  done
fi
[ -x "${CHROMIUM:-}" ] || die "no Chromium found: set CHROMIUM"
export CHROMIUM

layouts() {
  local out
  out=$("${python[@]}" tests/site.py)
  printf '%s\n' "$out"
  # Guards against a run that checked fewer pages or widths.
  [ "$out" = "32 layouts passed" ]
}

step "Shell syntax" bash -n scripts/verify.sh
step "Python syntax" python3 -c 'import ast, sys
for name in sys.argv[1:]: ast.parse(open(name, encoding="utf-8").read(), name)' tests/static.py tests/site.py
step "Pages, links, metadata, contact rule" python3 tests/static.py
step "Layout in Chromium" layouts
printf '\nverify: all passed\n'
