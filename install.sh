#!/usr/bin/env sh
# Installs the four ubench skills for Claude Code and Codex, with their hooks.
# usage: ./install.sh            install or update
#        ./install.sh uninstall  remove skills and hook entries
set -eu
cd "$(dirname "$0")"
python3 scripts/sync.py
python3 scripts/install.py "$@"
