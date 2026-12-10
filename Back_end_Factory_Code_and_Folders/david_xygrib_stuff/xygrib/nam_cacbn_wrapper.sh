#!/bin/bash

python -u ./nam_cacbn_download.py $1 > logs/nam_cacbn_download_$1.log

python -u ./process_nam_cacbn.py $1 > logs/nam_cacbn_process_$1.log

