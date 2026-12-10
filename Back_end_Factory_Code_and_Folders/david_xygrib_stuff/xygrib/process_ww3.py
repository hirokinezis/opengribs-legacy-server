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

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/ww3/")
print ("current directory is {}".format(os.getcwd()))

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
	statusRefDate = "%s - %s UTC" %  (datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d'), refhour)
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')
	statusRefDate = "%s - %s UTC" %  ((datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), refhour)

print("Refdate is %s" % refdate)

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))


## process the downloaded files
#####

## contatenate raw and unpack files to working directory
return_code = subprocess.call("cat raw/*.grb2 | wgrib2 - -set_grib_type simple -grib_out concat.tmp.grb2 > /dev/null ", shell=True)
print( "Cat return code is %d" % return_code )

## extract required fields only (sea stuff and without 2nd swell data
return_code = subprocess.call("grib_copy -w scaledValueOfFirstFixedSurface=1,discipline=10 concat.tmp.grb2 ocean.tmp.grb2", shell=True)
print( "Extraction return code is {}".format(return_code))

## set swell level code to surface
return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=1 -w typeOfFirstFixedSurface=241 ocean.tmp.grb2 ww3_p50_{}.grb2".format(refhour), shell=True)
print( "Grib_set return code is {}".format(return_code))

## remove temporary files
print("Removing temporary files")
# os.chdir("/home/david/xygrib/ww3")
# print "new directory is {}".format(os.getcwd())
griblist = glob.glob('*tmp*')
for grib in griblist:
	os.remove(grib)
	

## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 ww3_p50_{}.grb2 -match_inv -unix_time > ww3_p50_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

if (debug):
	print("Debug ending before transfer and delete")
	sys.exit()

## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh ww3_p50_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f ww3_p50_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## move new files to webserver
# print("transferring files to webserver")
# # return_code = subprocess.call("sudo mv -f ww3_p50_{}.* /var/www/grbsrv/data/".format(refhour), shell=True)
# return_code = subprocess.call("rsync -q --remove-source-files -e ssh ww3_p50_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
# print("Return code for transferring is {}".format(return_code))

## remove the sent files
# if (return_code == 0):
	# griblist = glob.glob('*.grb2')
	# for grib in griblist:
		# os.remove(grib)
	# griblist = glob.glob('*.inv')
	# for grib in griblist:
		# os.remove(grib)


## chown the files
# print("chowning the files")
# return_code = subprocess.call("sudo chown www-data:www-data /var/www/grbsrv/data/ww3*.*", shell=True)
# print("Return code for chown is {}".format(return_code))

## remove downloaded files
os.chdir("/home/david/xygrib/ww3/raw")
print ("new directory is {}".format(os.getcwd()))
griblist = glob.glob('*.gr*')
for grib in griblist:
	os.remove(grib)

os.chdir("/home/david/xygrib")
tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_ww3_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ww3_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing WW3 complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format((tend - tstart) / 60))
print("*******************************************************")

	
