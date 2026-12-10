#!/bin/bash

## set variables
NOW=$(date +"%d%m%y")
# NOW="111014"
HOST="www3.mg.uoa.gr"
USER="mfstep"
PASS="!lam"
LOGFILE="/home/ubuntu/skiron.log"
SKFILE="MFSTEP005_00"
# TIME=$(date +"%y-%m-%d %H:%M:%S")
echo "$(date +"%y-%m-%d %H:%M:%S") ************* NEW DOWNLOAD RUN ***************" > $LOGFILE
echo "************* NEW DOWNLOAD RUN ***************"

## goto and clean out Israel skiron download folder
cd /home/ubuntu/skiron/raw
rm -f *.gr*
echo "$(date +"%y-%m-%d %H:%M:%S") cleaned skiron local folder"  >>$LOGFILE
echo "cleaned skiron raw folder"  >> $LOGFILE

## ++++++++++++ get Skiron files from UOA ++++++++++++++
## check for new skiron forecast folder at uoa
ftp -inv $HOST >ftplog << FTP1
  user $USER $PASS
  passive
  cd /forecasts/Skiron/daily/005X005/$NOW
  ls
  bye
FTP1

RESULT=`grep -c "CWD command successful" ftplog` 
# echo "result is $RESULT"

if [ $RESULT -eq 0 ] ; then
  echo "$(date +"%y-%m-%d %H:%M:%S") no folder found for today's Skiron forecast! Exiting skiron_download.sh ***************" >>$LOGFILE
  echo "no folder found for today's Skiron forecast! Exiting skiron_download.sh ***************" 
  exit 1
else
  echo "$(date +"%y-%m-%d %H:%M:%S") today's Skiron forecast folder found" >>$LOGFILE
  echo "today's Skiron forecast folder found"
  COUNT=`grep -c "MFSTEP005_00$NOW" ftplog`
  echo "$(date +"%y-%m-%d %H:%M:%S") $COUNT Skiron forecast files found" >>$LOGFILE
  echo "$COUNT Skiron forecast files found"
fi
if [ $COUNT -lt 49 ] ; then
  echo "$(date +"%y-%m-%d %H:%M:%S") too few files found! *********** exiting! ******" >>$LOGFILE
  echo "too few files found! *********** exiting! ******" 
  exit 1
fi
## download required files. One for every hour up to 24 = 25 files 
I=3
# echo $I

echo "$(date +"%y-%m-%d %H:%M:%S") preparing to download skiron files" >>$LOGFILE
echo "preparing to download skiron files"

while [ $I -gt 0 ]; do
#   echo value of index is: $I
  let I=I-1
  let EXTCNT=$I
  EXT=`printf "%03d" $EXTCNT`
#   echo value of ext is: $EXT
  FN=$SKFILE$NOW
  FNEXT=$FN"_$EXT.grb"
  # if [ $(( $EXTCNT % 3 )) -eq 0 ] ; then
     # cp ../sk_download/$FNEXT ./
     # echo "copying file $FNEXT"
     # continue
  # fi
 ftp -inv $HOST >ftplog << FTP2
    user $USER $PASS
    passive
    cd /forecasts/Skiron/daily/005X005/$NOW
    get $FNEXT
    bye
FTP2

## check for missed file
 RESULT=`grep -c "No such file or directory" ftplog`
  if [ $RESULT -gt 0 ] ; then
   echo "$(date +"%y-%m-%d %H:%M:%S") Skiron file to download not found! ****** Exiting getfiles.sh ******" >> $LOGFILE
   echo "Skiron file to download not found! ****** Exiting getfiles.sh ******"
   exit 1
  else
   echo "$(date +"%y-%m-%d %H:%M:%S") successfully downloaded skiron file $FNEXT" >> $LOGFILE
   echo "successfully downloaded skiron file $FNEXT" 
  fi 

done
echo "$(date +"%y-%m-%d %H:%M:%S") completed Skiron download attempt"  >> $LOGFILE
echo "completed Skiron download attempt" 

echo "************* END DOWNLOAD RUN ***************" 

# remove unwanted variable keeping:
# UGRD - uwind component, VGRD - v wind component, TMP temp at 2m, SPFH - specific humidity
# TCDC - cloud cover, PRMSL - pressure as msl, APCP - precipitation
echo "$(date +"%y-%m-%d %H:%M:%S") removing unwanted vars in $1 and concatenating" >> $LOGFILE
echo "removing unwanted vars in $1 and concatinating"



FILES="MFSTEP*.grb"
N=0
for f in $FILES
do
  NEXT=`printf "%03d" $N`
  # do the job on each file 
  ~/bin/wgrib "MFSTEP005_00$NOW"_"$NEXT.grb" | awk '{if ($1 < 8) print $0}' FS=':' | ~/bin/wgrib -i "MFSTEP005_00$NOW"_"$NEXT.grb" -o reduced$NEXT.grb -grib   
  #>/dev/null 2>&1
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

~/bin/cnvgrib -g12 -p0 skiron.grb ../skiron.grb2 >/dev/null 2>&1

exit 0
