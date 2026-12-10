#!/bin/bash

cd /home/david/xygrib

python -u ./arpege_download.py $1 > logs/arpege_download_$1.log 2>&1

python -u ./process_arpege.py $1 > logs/arpege_process_$1.log 2>&1

