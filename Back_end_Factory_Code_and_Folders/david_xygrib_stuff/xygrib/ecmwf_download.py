#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()
print("*******************************************************")
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=5)).strftime('%H:%M')


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_ecmwf_status_wip.sh %s " % etaTime, shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ecm_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/ecmwf")
print ("current directory is {}".format(os.getcwd()))

## just in case, delete any remaining files
griblist = glob.glob('*.*2')
for grib in griblist:
	os.remove(grib)

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 8 hrs later 
## thus if current hour UTC is less than (refhour + 3) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 8) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print("Debug is {}".format(debug))


print("Downoading files")
# chdir to download folder
os.chdir("raw")
print("CWD is now {}".format(os.getcwd()))

if (debug == False):
	# clean old stuff
	print("Cleaning raw folder")
	griblist = glob.glob('*.bin')
	for grib in griblist:
		os.remove(grib)
	
	# download field files
	print("Downloading gribs")
	return_code = subprocess.call("wget --user=\"${ECMWF_FTP_USER:?}\" --password=\"${ECMWF_FTP_PASSWORD:?}\" -q -r -l1 -np -nd -R *_es_*,*_em_* ftp://diss.ecmwf.int/%s%s0000/A_H*.bin  >/dev/null " 
		% (refdate, refhour), shell=True)
	print("Return code for wget is {}".format(return_code))
	
# return to parent folder
os.chdir('../')

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")
	
