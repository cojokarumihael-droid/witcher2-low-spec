#!/usr/bin/env bash
set -eu
dir=$(cd -- "$(dirname -- "$0")" && pwd -P)
export DXVK_CONFIG_FILE="$dir/dxvk.conf"
exec "$@"
