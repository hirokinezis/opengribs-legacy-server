#!/bin/bash

cd /home/david/xygrib

python -u ./gwam_download.py $1 > logs/gwam_download_$1.log

python -u ./process_gwam.py $1 > logs/gwam_process_$1.log

