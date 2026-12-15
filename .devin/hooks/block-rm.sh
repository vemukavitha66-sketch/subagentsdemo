#!/usr/bin/env bash
cmd=$(jq -r '.tool_input.command // ""')
if printf '%s' "$cmd" | grep -Eq '(^|[;&|`(]|\$\(|\s)(sudo\s+|command\s+|\\)?(/usr/bin/|/bin/)?rm(\s|$)'; then
  echo "Blocked: rm commands are not allowed by project hook." >&2
  exit 2
fi
exit 0
