#!/bin/bash


# echo $1 $2 $3 $4 $5
# exit 0

NOW=$(date +"%d%m%y")
# NOW="111014"
LOGFILE="/home/ubuntu/grib/dailylog"
GRIBPATH="/home/ubuntu/grib/"
# TIME=$(date +"%y-%m-%d %H:%M:%S")
echo "$(date +"%y-%m-%d %H:%M:%S") ************* NEW SKIRON PROCESS RUN in process_files_hires for $1 ***************" >> $LOGFILE
echo "************* NEW SKIRON PROCESS RUN in process_files_hires for $1 ***************" 
# clean up sandpit
cd /home/ubuntu/grib/isr_sk_download/sandpit
rm -f *.grb
cd ..


## crop original files to geographic subdomain
echo "$(date +"%y-%m-%d %H:%M:%S") cropping $1" >> $LOGFILE
echo "cropping $1"

FILES="MFSTEP*.grb"
N=0
for f in $FILES
do
  NEXT=`printf "%03d" $N`
  # do the job on each file 
  ggrib $f sandpit/cropped$NEXT.grb $2 $3 $4 $5   >/dev/null 2>&1
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f cropped to cropped$NEXT.grb" >> $LOGFILE
#   echo "$f cropped to cropped$NEXT.grb" 
  let N=$N+1
  
done

# remove unwanted variable keeping:
# UGRD - uwind component, VGRD - v wind component, TMP temp at 2m, SPFH - specific humidity
# TCDC - cloud cover, PRMSL - pressure as msl, APCP - precipitation
echo "$(date +"%y-%m-%d %H:%M:%S") removing unwanted vars in $1 and concatenating" >> $LOGFILE
echo "removing unwanted vars in $1 and concatinating"

cd sandpit
FILES="cropped*.grb"
N=0
for f in $FILES
do
  NEXT=`printf "%03d" $N`
  # do the job on each file 
  wgrib cropped$NEXT.grb | awk '{if ($1 < 8) print $0}' FS=':' | wgrib -i cropped$NEXT.grb -o reduced$NEXT.grb -grib   >/dev/null 2>&1
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f reduced to reduced$NEXT.grb" >> $LOGFILE
#   echo "$f reduced to reduced$NEXT.grb" 
  
  ## concatenate output file to combined file with all forcast times
  cat reduced$NEXT.grb >> skiron.grb
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f reduced files concatenated to skiron.grb" >> $LOGFILE
#   echo "$f reduced files concatenated to skiron.grb" 
  
  let N=$N+1
  
done


echo "$(date +"%y-%m-%d %H:%M:%S") ************* NEW WAM PROCESS RUN  in process_files_hires.sh for $1 ***************" >> $LOGFILE
echo "************* NEW WAM PROCESS RUN  in process_files_hires.sh for $1 ***************" 
# clean the sandpit
cd /home/ubuntu/grib/isr_wam_download/sandpit
# cd /home/ubuntu/grib/low_isr_wam_download/sandpit
rm -f *.grb
cd ..

## crop original files to geographic subdomain
echo "$(date +"%y-%m-%d %H:%M:%S") cropping WAM for $1" >> $LOGFILE
echo " cropping WAM for $1"

FILES="WAM00*.grb"
N=0
for f in $FILES
do
  if [ $N -gt 48 ]
  then
    break
  fi
  NEXT=`printf "%03d" $N`
  # do the job on each file 
  ggrib $f sandpit/cropped$NEXT.grb $2 $3 $4 $5   >/dev/null 2>&1
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f cropped to cropped$NEXT.grb" >> $LOGFILE
#   echo "$f cropped to cropped$NEXT.grb" 
  let N=$N+1
  
done

#remove unwanted variable keeping:
# HTSGW - significant height of wind and swell waves, 
# WVDIR - wind wave direction,
# WVPER - mean period of wind waves
# SWELL - sig height of swell waves
# WVHGT - wind wave height
# SWDIR - swell wave direction
# SWPER - mean period of swell waves
echo "$(date +"%y-%m-%d %H:%M:%S") removing unwanted vars in $1 WAM and concatenating" >> $LOGFILE
echo "removing unwanted vars in $1 WAM and concatinating"

cd sandpit
FILES="cropped*.grb"
N=0
for f in $FILES
do
  NEXT=`printf "%03d" $N`
  # do the job on each file 
  wgrib cropped$NEXT.grb | awk '{if ($1 == 1 || $1 == 5 || $1 == 6 ||$1 == 7 || $1 == 8 || $1 == 9 || $1 == 10) print $0}' FS=':' | wgrib -i cropped$NEXT.grb -o redwam$NEXT.grb -grib  >/dev/null 2>&1
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f reduced to reduced$NEXT.grb" >> $LOGFILE
#   echo "$f reduced to reduced$NEXT.grb" 
  
  ## concatenate output file to combined file with all forcast times
  cat redwam$NEXT.grb >> wam.grb
# TODO check success
#   echo "$(date +"%y-%m-%d %H:%M:%S") $f reduced files concatenated to wam.grb" >> $LOGFILE
#   echo "$f reduced files concatenated to wam.grb" 
  
  let N=$N+1
  
done

# final touches
# concatinate wind and waves to final
cd /home/ubuntu/grib
cat /home/ubuntu/grib/isr_sk_download/sandpit/skiron.grb /home/ubuntu/grib/isr_wam_download/sandpit/wam.grb > /home/ubuntu/grib/final/$1_SKIRON_WAM_$NOW.grb
# TODO check success

echo "$(date +"%y-%m-%d %H:%M:%S") $f final uncompressed file created in final/SKIRON_WAM_$NOW" >> $LOGFILE
echo "$f final uncompressed file created in final/SKIRON_WAM_$NOW"
  
bzip2 -f /home/ubuntu/grib/final/$1_SKIRON_WAM_$NOW.grb
# TODO check success
sudo cp /home/ubuntu/grib/final/$1_SKIRON_WAM_$NOW.grb.bz2  /var/www/openskiron.org/public_html/gribs_hifreq/$1_SKIRON_WAM_$NOW.grb.bz2
sudo chown www-data:www-data /var/www/openskiron.org/public_html/gribs_hifreq/$1_SKIRON_WAM_$NOW.grb.bz2 
echo "$(date +"%y-%m-%d %H:%M:%S") $f final compressed file created in final/$1_SKIRON_WAM_$NOW.grb.bz2" >> $LOGFILE
echo "$f final compressed file created in final/$1_SKIRON_WAM_$NOW.grb.bz2"
  

exit 0

