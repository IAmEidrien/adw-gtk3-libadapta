#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail
guard=$PWD/scripts/check-upstream.sh
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
git init -q -b main "$work"
cd "$work"
git config user.name 'Sync test'
git config user.email 'sync-test@example.invalid'
mkdir -p src
printf 'upstream\n' > src/theme.css
git add .
git commit -qm 'Common ancestor'
base=$(git rev-parse HEAD)
git branch upstream
echo 'fork-only' > fork.css
git add .
git commit -qm 'Keep a fork-only change'

git switch -q upstream
echo 'upstream change' >> src/theme.css
git commit -qam 'Change upstream styling'
bash "$guard" "$base" HEAD
git switch -q main
git merge --quiet --no-ff --no-commit upstream
test "$(cat fork.css)" = 'fork-only'
test "$(tail -1 src/theme.css)" = 'upstream change'
git merge --abort

git switch -q upstream
mkdir -p src/libadapta-1.5
echo 'base CSS' > src/libadapta-1.5/base.css
git add .
git commit -qm 'Add overlapping support'
if GITHUB_STEP_SUMMARY= bash "$guard" "$base" HEAD 2>error.log; then
    echo 'The overlap guard accepted a new libadapta hook' >&2
    exit 1
fi
grep -q 'Review overlap' error.log

git switch -q --detach "$base"
printf 'upstream edit\n' > src/theme.css
git commit -qam 'Edit shared styling upstream'
upstream_edit=$(git rev-parse HEAD)
git switch -q main
printf 'fork edit\n' > src/theme.css
git commit -qam 'Edit the same line in the fork'
if git merge --quiet --no-ff --no-commit "$upstream_edit" >conflict.log 2>&1; then
    echo 'The conflict test merged changes to the same line' >&2
    exit 1
fi
grep -q 'CONFLICT' conflict.log
git merge --abort
test "$(cat src/theme.css)" = 'fork edit'

echo 'Sync guard preserves fork files and flags overlaps and conflicts'
