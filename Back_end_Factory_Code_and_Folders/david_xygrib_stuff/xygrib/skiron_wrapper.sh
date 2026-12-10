#!/bin/bash

AREAS=( Cyprus Crete Aegean Ionian Adriatic Sicily Baleares Riviera Malaga Tunisia Black_W Black_E Azov)
HIRESAREAS=( Cyprus_hifreq Crete_hifreq Aegean_hifreq Ionian_hifreq Adriatic_hifreq Sicily_hifreq Baleares_hifreq Riviera_hifreq Malaga_hifreq Tunisia_hifreq Black_W_hifreq Black_E_hifreq Azov_hifreq)
MAPCOUNT=13
W=( 27 22 22 17 12 11 0 0 -7 7 27 33 34)
S=( 30.75 31 36 36 41 35 36 40 34.5 32.5 40.5 40.5 44.7)
E=( 36.3 29 30 23 20 19 12 13 1 13 34 41.9 40)
N=(37 38 41.5 41.5 46 41 41 45 41 38 47 45.5 47.6)

cd /home/ubuntu/grib
rm -f dailylog
#download normal definition (3hrs) files
./getfiles.sh
#check success
if [ $? -gt 0  ] 
then
    echo -e '\ngetfiles.sh exited with error. Stopping Skiron/WAM production' >&2
    # but at least try and get WAH hifreq files for WRF production
    /home/ubuntu/grib/get_wam_hi_only.sh
    exit 1

fi


## build regular files
for (( i=0;i<13;i++ )) ; do
  ./process_files.sh ${AREAS[${i}]} ${W[${i}]} ${S[${i}]} ${E[${i}]} ${N[${i}]}
  # TODO check success
done

## get extra files and copy existing for hires files
# ./getfiles_hires.sh

## build hires files
# for (( i=0;i<13;i++ )) ; do
  # ./process_files_hires.sh ${HIRESAREAS[${i}]} ${W[${i}]} ${S[${i}]} ${E[${i}]} ${N[${i}]}
# done


## delete old published files
if [[ $( ls /home/ubuntu/grib/final/ -1 | wc -l ) -gt 26 ]] ; then
  find /home/ubuntu/grib/final/ -mmin +1680 -exec rm {} \;
fi

if [[ $(  ls /var/www/openskiron.org/public_html/gribs_skiron/ -1 | wc -l ) -gt 13 ]] ; then
  sudo find /var/www/openskiron.org/public_html/gribs_skiron/ -mmin +240 -exec rm {} \;
fi
# if [[ $(  ls /var/www/openskiron.org/public_html/gribs_hifreq/ -1 | wc -l ) -gt 13 ]] ; then
  # sudo find /var/www/openskiron.org/public_html/gribs_hifreq/ -mmin +240 -exec rm {} \;
# fi
#
echo "***************FINISHED AND DONE - THANK YOU ****************"
exit 0
