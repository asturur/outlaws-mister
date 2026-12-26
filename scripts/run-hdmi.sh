#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LD_LIBRARY_PATH="$PWD/lib"
export TFE_DATA_HOME="${TFE_DATA_HOME:-$PWD/user}" TFE_GAME_DATA="$PWD/game-data"
export PND_240P=0 PND_SPLASH=0 PND_MODE="${PND_MODE:-800x600}"
export PND_AUDIO_CORE=1 PND_DRIVER_CORE=0
mkdir -p "$TFE_DATA_HOME"
exec ./outlaws-mister "$@"
