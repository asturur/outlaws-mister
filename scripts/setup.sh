#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
revision=b57597d801af1550a76c92ad78a88c5c64123dae
if [[ ! -e TheForceEngine ]]; then
    git clone --single-branch --branch pinedra-outlaws \
        https://github.com/asturur/TheForceEngine.git TheForceEngine
    if [[ $(git -C TheForceEngine rev-parse HEAD) != "$revision" ]]; then
        git -C TheForceEngine checkout --detach "$revision"
    fi
fi
if [[ ! -e TheForceEngine/.git || $(git -C TheForceEngine rev-parse HEAD) != "$revision" ]]; then
    echo "Existing TheForceEngine checkout left untouched. Expected $revision." >&2
    exit 1
fi
echo "Gallery engine at $revision"
