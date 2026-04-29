#!/usr/bin/env bash
set -euo pipefail

if ! command -v npm >/dev/null 2>&1; then
  printf '%s\n' "npm is required to install agent-browser." >&2
  exit 1
fi

package_spec="agent-browser"
if [[ -n "${AGENT_BROWSER_VERSION:-}" ]]; then
  package_spec="agent-browser@${AGENT_BROWSER_VERSION}"
fi

printf '%s\n' "Installing ${package_spec} via npm..."
npm install -g "${package_spec}"

if [[ "${AGENT_BROWSER_SKIP_BROWSER_INSTALL:-0}" == "1" ]]; then
  printf '%s\n' "Skipping browser binary installation because AGENT_BROWSER_SKIP_BROWSER_INSTALL=1."
  agent-browser --version
  exit 0
fi

install_args=()
if [[ "${AGENT_BROWSER_INSTALL_WITH_DEPS:-0}" == "1" ]]; then
  install_args+=(--with-deps)
fi

printf '%s\n' "Running agent-browser install ${install_args[*]:-}..."
agent-browser install "${install_args[@]}"
agent-browser --version

