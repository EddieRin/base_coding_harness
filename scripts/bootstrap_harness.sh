#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  printf '%s\n' "usage: ./scripts/bootstrap_harness.sh <target-project>" >&2
  exit 1
fi

target="$1"
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/.." && pwd)"

extra_args=()
if [[ -n "${BOOTSTRAP_ARGS:-}" ]]; then
  read -r -a extra_args <<< "${BOOTSTRAP_ARGS}"
fi

python "${repo_root}/scripts/bootstrap_harness.py" \
  --template "${repo_root}" \
  --target "${target}" \
  "${extra_args[@]}"

