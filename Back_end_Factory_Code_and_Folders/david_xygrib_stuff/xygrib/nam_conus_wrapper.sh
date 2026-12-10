#!/bin/bash

python -u ./nam_conus_download.py $1 > logs/nam_conus_download_$1.log

python -u ./process_nam_conus.py $1 > logs/nam_conus_process_$1.log

