#!/bin/bash

cd /home/david/xygrib

python -u ./nam_conus_download.py $1 > logs/nam_conus_download_$1.log

python -u ./process_nam_conus.py $1 > logs/nam_conus_process_$1.log

python -u ./nam_cacbn_download.py $1 > logs/nam_cacbn_download_$1.log

python -u ./process_nam_cacbn.py $1 > logs/nam_cacbn_process_$1.log

python -u ./nam_pacific_download.py $1 > logs/nam_pacific_download_$1.log

python -u ./process_nam_pacific.py $1 > logs/nam_pacific_process_$1.log

