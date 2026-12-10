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
gwam = []
gwam.append({"name":"swh"})
gwam.append({"name":"mdww"})
gwam.append({"name":"shww"})
gwam.append({"name":"mpww"})
gwam.append({"name":"mdts"})
gwam.append({"name":"shts"})
gwam.append({"name":"mpts"})
gwam.append({"name":"mwd"})
gwam.append({"name":"tm10"})


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_gwam_status_wip.sh %s " % etaTime, shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/gwa_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/gwam")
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

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 4) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 4) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print("Debug is {}".format(debug))

for f in gwam:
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
		return_code = subprocess.call("wget --no-check-certificate -q -r -l1 -np -nd https://opendata.dwd.de/weather/maritime/wave_models/gwam/grib/%s/%s/ -A '*%s%s*.bz2'  >/dev/null " 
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
	
