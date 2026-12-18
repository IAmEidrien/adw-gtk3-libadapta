#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
set -euo pipefail
base=$1
upstream=$2

review() {
    printf '::error title=Upstream sync needs review::%s\n' "$1" >&2
    if [[ -n ${GITHUB_STEP_SUMMARY:-} ]]; then
        printf '%s\n' "$1" >> "$GITHUB_STEP_SUMMARY"
    fi
    exit 1
}

paths=$(git diff --name-only "$base" "$upstream")
patch=$(git diff --no-ext-diff --unified=0 "$base" "$upstream" -- src meson.build scripts)
if grep -Eiq '(^|/)(libadwaita-1[.]5|libadapta(-1[.]5)?|compat)([./_-]|$)' <<< "$paths" ||
   grep -Eiq '^[+]([^+].*)?(libadwaita-1[.]5|libadapta(-1[.]5)?|resource:///org/gnome/Adapta)' <<< "$patch"; then
    review "Upstream may implement the same versioned theme hooks. Review overlap before merging."
fi
if grep -Eq '^\.github/workflows/' <<< "$paths"; then
    review "Upstream changed GitHub Actions workflows. Review and merge with workflow-write permission."
fi
