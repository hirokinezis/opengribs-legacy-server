#!/bin/bash
#
# requires three args - refhour, refDate - Time and updated time
##################################

# prepare array with texts
arr[0]="$1"
arr[1]="$2"
arr[2]="$3"
arr[3]="available;"


# write the updated status to the file
printf "%s\n" "${arr[@]}" > /home/david/xygrib/status/ice_status.txt

