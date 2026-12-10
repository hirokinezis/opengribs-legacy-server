#!/bin/bash

cd /home/david/xygrib

python -u ./ww3_download.py $1 > logs/ww3_download_$1.log

python -u ./process_ww3.py $1 > logs/ww3_process_$1.log

