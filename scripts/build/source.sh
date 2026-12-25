#!/usr/bin/env bash
# Takes the app's source (SOURCE, REF, TOKEN) into the folder $1 and prints nothing about it: the log
# of a public repo is public, and actions/checkout prints the title of the commit it takes.
# The token goes to git through its environment only, never to .git/config.
# Output: commit=<sha>
set -euo pipefail
DIR=${1:?folder}
case "$SOURCE" in *[!A-Za-z0-9._/-]*|/*|*/|*/*/*) echo "::error::source_repo must be owner/name"; exit 1 ;; */*) ;; *) echo "::error::source_repo must be owner/name"; exit 1 ;; esac
case "${REF:-}" in -*) echo "::error::ref is not a branch, tag or SHA"; exit 1 ;; esac
if [ -n "${TOKEN:-}" ]; then
  BASIC=$(printf 'x-access-token:%s' "$TOKEN" | base64 | tr -d '\n')
  [ "${GITHUB_ACTIONS:-}" != true ] || echo "::add-mask::$BASIC"
  export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="http.https://github.com/.extraheader" GIT_CONFIG_VALUE_0="AUTHORIZATION: basic $BASIC"
fi
export GIT_TERMINAL_PROMPT=0
git init -q "$DIR" 2>/dev/null
git -C "$DIR" remote add origin "https://github.com/$SOURCE"
for try in 1 2 3; do
  if git -C "$DIR" fetch -q --depth 1 origin "${REF:-HEAD}" >/dev/null 2>&1; then
    git -C "$DIR" checkout -q --detach FETCH_HEAD >/dev/null 2>&1
    echo "commit=$(git -C "$DIR" rev-parse HEAD)" >> "${GITHUB_OUTPUT:-/dev/null}"
    echo "App source ready"
    exit 0
  fi
  sleep $((try * 5))
done
echo "::error::The app source could not be read: check source_repo, ref and the SOURCE_REPO_TOKEN secret"
exit 1
