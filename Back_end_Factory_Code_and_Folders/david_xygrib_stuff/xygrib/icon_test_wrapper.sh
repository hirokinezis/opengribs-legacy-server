#!/bin/bash

python -u ./icon_download_test.py $1 >> logs/icon_download_$1.log

python -u ./process_icon_test.py $1 >> logs/icon_process_$1.log

