#!/bin/bash

cd /home/david/xygrib

python -u ./arpege_eu_download.py $1 > logs/arpege_eu_download_$1.log

python -u ./process_arpege_eu.py $1 > logs/arpege_eu_process_$1.log

