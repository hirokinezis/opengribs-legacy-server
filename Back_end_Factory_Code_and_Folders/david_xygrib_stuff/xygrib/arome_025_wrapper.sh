#!/bin/bash

cd /home/david/xygrib

python -u ./arome_025_download.py $1 > logs/arome_025_download_$1.log

python -u ./process_arome_025.py $1 > logs/arome_025_process_$1.log

