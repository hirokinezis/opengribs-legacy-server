#!/bin/bash
#
# requires one arg - estimated finish time UTC for data preparation
##################################

# read 4 lines from current status file
mapfile -t arr < /home/david/xygrib/status/ncb_status.txt

# prepare new text for fourth line
arr[3]="working;$1"


# rewrite the file with the first three lines unchanged and with new status message
printf "%s\n" "${arr[@]}" > /home/david/xygrib/status/ncb_status.txt

