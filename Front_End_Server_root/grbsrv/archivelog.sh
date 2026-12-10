#!/bin/bash

D=$(date +'%Y%m%d')
# echo $D
cd /var/www/grbsrv
tar -czf "requests$D.tgz" request.log --remove-files
