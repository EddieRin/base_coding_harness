#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
allowed_file="${repo_root}/.harness/tools/allowed_tools.md"

if [[ ! -f "${allowed_file}" ]]; then
  printf '%s\n' "Missing allowed tools file: ${allowed_file}" >&2
  exit 1
fi

printf '%s\n' "Use only tools listed in .harness/tools/allowed_tools.md."

