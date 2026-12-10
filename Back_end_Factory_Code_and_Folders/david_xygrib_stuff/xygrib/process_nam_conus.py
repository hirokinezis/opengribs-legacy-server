#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()
print("********************************************")
print("Started processing NAM CONUS at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/nam_conus/")
print ("current directory is {}".format(os.getcwd()))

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
	statusRefDate = "%s - %s UTC" %  (datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d'), refhour)
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')
	statusRefDate = "%s - %s UTC" %  ((datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), refhour)

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))


## process the downloaded files


## concatinate and regrid
print("Concatinating and regridding")
return_code = subprocess.call("cat raw/nam*.grb2 | wgrib2 - -new_grid_winds grid -new_grid latlon -153:962:0.108 12:458:0.108 concat_tmp.grb2 > /dev/null ", shell=True)
print("Return code for concatinating and regridding is {}".format(return_code))

## sort
print("Sorting") 
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -grib nam_conus_12km_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

## pack
# print("Packing")
# return_code = subprocess.call("wgrib2 sorted_tmp.grb2 -set_grib_type c3 -grib_out gfs_p25_{}.grb2 > /dev/null ".format(refhour), shell=True)
# print("Return code for packing is {}".format(return_code))


## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 nam_conus_12km_{}.grb2 -match_inv -unix_time > nam_conus_12km_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

## remove temporary files
if ( not debug ) :
	print("Removing temporary files")
	os.chdir("/home/david/xygrib/nam_conus")
	print ("new directory is {}".format(os.getcwd()))
	griblist = glob.glob('*tmp*')
	for grib in griblist:
		os.remove(grib)
	
## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh nam_conus_12km_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f nam_conus_12km_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))


# ## transfer new files to webserver
# if ( not debug ) :
	# print("Transferring files to webserver")
	# return_code = subprocess.call("rsync -q --remove-source-files -e ssh nam_conus_12km_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
	# print("Return code for transferring is {}".format(return_code))


## remove downloaded files
if ( not debug ) :
	os.chdir("/home/david/xygrib/nam_conus/raw")
	print ("new directory is {}".format(os.getcwd()))
	griblist = glob.glob('nam*.grb2')
	for grib in griblist:
		os.remove(grib)

os.chdir("/home/david/xygrib")
tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
if ( not debug ) :
	print("updating status file")
	return_code = subprocess.call("sudo ./set_nam_conus_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/nco_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))


## done
print("\nProcessing NAM CONUS completed\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format(((tend - tstart) / 60)))
print("*******************************************************")

	
