#!/bin/sh
set -eu
cd "$(dirname "$0")"
export MPLBACKEND=Agg
python3 -m unittest discover -v
