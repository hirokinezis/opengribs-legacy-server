#!/bin/bash

#         $1          $2       $3   $4          $5         $6        $7       $8   		$9
#      modelcycle interval endDate rectangle filterStr filepath  startfcst    cycle	  remoteFileName

# echo "In getwave22.sh $1 $2 $3 $4 $5 $6 $7 $8" >> /var/www/grbsrv/debug/debug.log


ssh david@googleserver 'bash -s' <  wave_remote_script.sh $1 $2 $3 "'$4'" "'$5'" $6 $7 $8  

rsync --remove-source-files -I -W -q -e ssh david@googleserver:$6 /var/www/grbsrv/downloads/$9/wave.grb2
# rsync  -I -W -e ssh david@googleserver:$6 /var/www/grbsrv/downloads/$9/wave.grb2
