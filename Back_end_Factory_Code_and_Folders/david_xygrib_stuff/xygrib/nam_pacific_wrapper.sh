#!/bin/bash

python -u ./nam_pacific_download.py $1 > logs/nam_pacific_download_$1.log

python -u ./process_nam_pacific.py $1 > logs/nam_pacific_process_$1.log

