   #!/bin/bash

#        $1          $2        $3   $4       $5    $6        $7      $8
#      modelcycle interval endDate rect filterStr filepath  start   cycle
mylog=/home/david/xygrib/remote/log.txt
# echo "Start of log called by wave_remote" > $mylog
# echo $1 >> $mylog
# echo $2 >> $mylog
# echo $3 >> $mylog
# echo $4 >> $mylog
# echo $5 >> $mylog
# echo $6 >> $mylog
# echo $7 >> $mylog

read x y <<< $4

# echo $x >> $mylog
# echo $y >> $mylog

# echo "End of log" >> $mylog
# cat $mylog > /dev/stdout



# START=`date +"%s%3N"`


cd /home/david/xygrib/remote/data

egrep "($5)" $1.inv \
| awk -F:  -v inv=$2 -v end=$3 -v start=$7 -v cyc=$8 '{ if ((substr($20,9) >= (start - 1)) && (substr($20,9) <= end) && ((substr($20,9)/3600 + cyc) % inv == 0)) print }' \
| /usr/local/bin/wgrib2 $1.grb2 -i -ncpu 2 -set_grib_type c3 -small_grib $x $y $6 > /dev/null


