#!/bin/bash

cd /home/david/xygrib

python -u ./icon_eu_download.py $1 > logs/icon_eu_download_$1.log 2>&1

python -u ./process_icon_eu.py $1 > logs/icon_eu_process_$1.log 2>&1

