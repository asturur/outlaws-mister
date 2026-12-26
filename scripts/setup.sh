#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
revision=119b2b5b154c5946c80a702e94b50bf5aa9bcf19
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
echo "Outlaws TFE engine at $revision"
