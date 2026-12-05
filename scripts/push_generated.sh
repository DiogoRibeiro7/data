#!/usr/bin/env bash
# Run a generator on main, commit what it changed and push the commit to main.
#
# Usage: scripts/push_generated.sh "commit message" command [args...]
#
# When another merge lands on main while the generator runs, the push is not a fast-forward.
# The script then resets to the latest main, runs the generator again and retries, so a sync is
# never lost to a race. Writes pushed=true to $GITHUB_OUTPUT when a commit reached main.
set -euo pipefail

message="$1"
shift
attempts=3

git config user.name "Diogo Ribeiro"
git config user.email "diogo_dj@hotmail.com"

for attempt in $(seq 1 "$attempts"); do
  "$@"
  if [ -z "$(git status --porcelain)" ]; then
    echo "Generated files already match main."
    exit 0
  fi
  git add -A
  git commit -q -m "$message"
  if git push origin HEAD:main; then
    echo "pushed=true" >> "${GITHUB_OUTPUT:-/dev/null}"
    exit 0
  fi
  echo "main moved during attempt $attempt; regenerating on the latest main"
  git fetch -q origin main
  git reset -q --hard origin/main
done

echo "::error::could not push the generated files after $attempts attempts"
exit 1
