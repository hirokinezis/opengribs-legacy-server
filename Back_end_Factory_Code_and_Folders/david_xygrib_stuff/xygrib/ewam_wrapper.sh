#!/bin/bash

cd /home/david/xygrib

python -u ./ewam_download.py $1 > logs/ewam_download_$1.log 2>&1

python -u ./process_ewam.py $1 > logs/ewam_process_$1.log 2>&1

