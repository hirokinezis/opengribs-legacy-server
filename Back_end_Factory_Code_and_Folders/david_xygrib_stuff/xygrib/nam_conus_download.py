#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

debug = False
if (len(sys.argv) == 3) :
	debug = True

tstart = time.time()
print("*******************************************************")
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=6)).strftime('%H:%M')

## update status file
if ( not debug ) :
	print("updating status file")
	return_code = subprocess.call("sudo ./set_nam_conus_status_wip.sh %s " % etaTime, shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/nco_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))


# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/nam_conus/raw")
print ("current directory is {}".format(os.getcwd()))

## just incase, delete any remaining files
griblist = glob.glob('nam*.grb2')
for grib in griblist:
	os.remove(grib)

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 2 hrs later 
## thus if current hour UTC is less than (refhour + 2) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 2) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is %s" % refdate)

	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))

url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_nam.pl\
?file=nam.t{}z.awphys{:02d}.tm00.grib2\
&lev_10_m_above_ground=on&lev_2_m_above_ground=on\
&lev_entire_atmosphere_%5C%28considered_as_a_single_layer%5C%29=on\
&lev_mean_sea_level=on&lev_surface=on&var_APCP=on&var_CAPE=on&var_CIN=on\
&var_GUST=on&var_PRMSL=on&var_REFC=on&var_RH=on&var_SNOD=on&var_TCDC=on&var_TMP=on\
&var_UGRD=on&var_VGRD=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90\
&dir=%2Fnam.{}"

## download 
for i in range(0,37,1):
	print ("Downloading grib for f{:02d}".format(i))
	return_code = subprocess.call('wget  -q -O nam_conus.{}.t{}z.f{:02d}.grb2 "{}" > /dev/null '.format(refdate, refhour, i, url.format(refhour, i, refdate)), shell=True)
	print("Return code for wget is {}".format(return_code))
	time.sleep(0.5)

for i in range(39,85,3):
	print ("Downloading grib for f{:02d}".format(i))
	return_code = subprocess.call('wget -q -O nam_conus.{}.t{}z.f{:02d}.grb2 "{}" > /dev/null '.format(refdate, refhour, i, url.format(refhour, i, refdate)), shell=True)
	print("Return code for wget is {}".format(return_code))
	time.sleep(0.5)

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format((tend - tstart) / 60))
print("*******************************************************")
	
