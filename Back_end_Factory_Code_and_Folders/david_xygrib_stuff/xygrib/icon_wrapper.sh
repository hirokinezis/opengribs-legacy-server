#!/bin/bash

cd /home/david/xygrib

python -u ./icon_download.py $1 > logs/icon_download_$1.log 2>&1

python -u ./process_icon.py $1 > logs/icon_process_$1.log 2>&1

