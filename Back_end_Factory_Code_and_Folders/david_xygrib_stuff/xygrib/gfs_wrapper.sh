#!/bin/bash

cd /home/david/xygrib

python -u ./gfs_download.py $1 > logs/gfs_download_$1.log

python -u ./process_gfs.py $1 > logs/gfs_process_$1.log

