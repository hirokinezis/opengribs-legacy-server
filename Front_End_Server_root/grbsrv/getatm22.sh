#!/bin/bash
   
#        $1          $2        $3   $4       $5    $6               $7      $8
#      modelcycle interval endDate rect filterStr remotefilepath  cycle    remoteFileName



# modcyc=nam_conus_12km_18
# interval=1
# enddate=$(date -d "2025-05-30 18:00:00" +%s)
# rect='-85:-79 24.5:35'
# filterstr=":UGRD:10 m|:VGRD:10 m"
# filepath=../nam.grb2
# cycle=18

# echo "In getatm22.sh $1 $2 $3 $4 $5 $6 $7" >> /var/www/grbsrv/debug/debug.log

ssh david@googleserver 'bash -s' <  atm_remote_script.sh $1 $2 $3 "'$4'" "'$5'" $6 $7 $8

rsync --remove-source-files -I -W -q -e ssh david@googleserver:$6 /var/www/grbsrv/downloads/$8/atm.grb2
# rsync  -I -W -e ssh david@googleserver:$6 /var/www/grbsrv/downloads/$8/atm.grb2
