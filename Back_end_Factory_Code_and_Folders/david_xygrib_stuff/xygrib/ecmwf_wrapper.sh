#!/bin/bash

cd /home/david/xygrib

python -u ./ecmwf_download.py $1 > logs/ecmwf_download_$1.log

python -u ./process_ecmwf.py $1 > logs/ecmwf_process_$1.log

