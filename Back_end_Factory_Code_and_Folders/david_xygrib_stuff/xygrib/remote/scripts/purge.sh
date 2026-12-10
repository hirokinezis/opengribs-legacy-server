#!/bin/bash

#####
# purges any folder and recursive file matching arg and wildcard
# get rid of old download folders older than 10 min

target_dir="/home/david/xygrib/remote/jobs"

cd $target_dir
current_dir=$(pwd)

if [ "$current_dir" = "$target_dir" ]; then

	find . -mmin +10 -exec rm -f {} \;

fi