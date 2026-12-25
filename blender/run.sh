#!/bin/bash
# full build: ./run.sh "squish crispy frost glass asmr"
cd "$(dirname "$0")"
for s in $1; do python3 build.py $s --res 360 --spp 12 --skip 2>&1 | grep --line-buffered -E "^(squish|crispy|frost|glass|asmr)-|FAIL|Error|File \"/home|File \"<" ; done
