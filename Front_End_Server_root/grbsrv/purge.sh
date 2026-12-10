#!/bin/bash

#####
# purges any folder and recursive file matching arg and wildcard
# get rid of old download folders older than 10 min
cd /var/www/grbsrv/downloads

find . -mmin +10 -exec rm -rf {} \;

# then get rid of any ip flag folders older than 10 min
cd /var/www/grbsrv/ips

find . -mmin +10 -exec rm -rf {} \;

cd ../