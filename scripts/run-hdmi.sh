#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="$PWD/lib"
export PND_240P=0 PND_SPLASH=0 PND_MODE=800x600
export PND_AUDIO_CORE=1 PND_DRIVER_CORE=0
exec ./outlaws-gallery game-data "$@"
