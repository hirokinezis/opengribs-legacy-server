#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

debug = False

tstart = time.time()
print("*******************************************************")
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=7)).strftime('%H:%M')

## update status file
if (debug == False):
	print("updating status file")
	return_code = subprocess.call("sudo ./set_ww3_status_wip.sh %s " % etaTime, shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ww3_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))


# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/ww3/raw")
print ("current directory is %s" % os.getcwd())

## just in case, delete any remaining files
griblist = glob.glob('*.gr*')
for grib in griblist:
	os.remove(grib)

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 6) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 4) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is %s" % refdate)

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))


#http://www.ftp.ncep.noaa.gov/data/nccf/com/wave/prod/multi_1.20180427/multi_1.glo_30mext.t12z.f039.grib2
# url = "https://www.ftp.ncep.noaa.gov/data/nccf/com/wave/prod/multi_1.{}/multi_1.glo_30mext.t{}z.f{:03d}.grib2" 
# url = "https://www.ftp.ncep.noaa.gov/data/nccf/com/gfs/prod/gfs.{}/{}/wave/gridded/gfswave.t{}z.global.0p25.f{:03d}.grib2" 
url = "https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod/gfs.{}/{}/wave/gridded//gfswave.t{}z.global.0p25.f{:03d}.grib2" 
print ("Url is {}".format(url))
## download f000, f003, f006 ... f240
for i in range(0,181,3):
	print ("Downloading grib for f{:03d}".format(i))
	# return_code = subprocess.call('wget -q -O ww3_glo.{}.t{}z.f{:03d}.grb2 "{}" > /dev/null '.format(refdate, refhour, i, url.format(refdate, refhour, refhour, i)), shell=True)
	return_code = subprocess.call('wget -q -O ww3_glo.{}.t{}z.f{:03d}.grb2 "{}" > /dev/null '.format(refdate, refhour, i, url.format(refdate, refhour, refhour, i)), shell=True)
	print("Return code for wget is {}".format(return_code))
	time.sleep(0.5)


	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format((tend - tstart) / 60))
print("*******************************************************")
	
