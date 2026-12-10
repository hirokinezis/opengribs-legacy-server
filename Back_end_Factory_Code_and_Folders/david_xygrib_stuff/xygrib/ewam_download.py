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

## array of vars to drive the download
ewam = []
ewam.append({"name":"swh"})
ewam.append({"name":"mdww"})
ewam.append({"name":"shww"})
ewam.append({"name":"mpww"})
ewam.append({"name":"mdts"})
ewam.append({"name":"shts"})
ewam.append({"name":"mpts"})
ewam.append({"name":"mwd"})
ewam.append({"name":"tm10"})


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_ewam_status_wip.sh %s " % etaTime, shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ewa_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/ewam")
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

## cycle publish at about 3 hrs later 
## thus if current hour UTC is less than (refhour + 3) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 3) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print("Debug is {}".format(debug))

for f in ewam:
	fname = f["name"]
	print("Processing field {}".format(fname))
	# chdir to field folder
	os.chdir(fname)
	print("CWD is now {}".format(os.getcwd()))

	if (debug == False):
		# clean old stuff
		print("Cleaning folder {}".format(fname))
		griblist = glob.glob('*.*2')
		for grib in griblist:
			os.remove(grib)
		
		# download field files
		print("Downloading gribs for field {}".format( fname))
		return_code = subprocess.call("wget --no-check-certificate -q -r -l1 -np -nd https://opendata.dwd.de/weather/maritime/wave_models/ewam/grib/%s/%s/ -A '*%s%s*.bz2'  >/dev/null " 
			% (refhour, fname, refdate, refhour), shell=True)
		print("Return code for wget is {}".format(return_code))
		print("Bunziping downloaded files")
		return_code = subprocess.call("bunzip2 *.bz2", shell=True)
		print("Return code for bunzipping is {}".format(return_code))
		
	# return to parent folder
	os.chdir('../')

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")
	
