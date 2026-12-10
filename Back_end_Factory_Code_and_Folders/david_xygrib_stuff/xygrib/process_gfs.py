#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()
print("********************************************")
print("Started processing GFS at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/gfs25/")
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

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))


## process the downloaded files



## concatinate and normalize accum and average fields
print("Normalizing accumulative and average fields")
return_code = subprocess.call("cat raw/gfs*f???.grb2 | wgrib2 - -match '(:APCP:|:CFRZR:|:CSNOW:|:TCDC:)' \
-if ':APCP:' -ncep_norm apcp_tmp.grb2 \
-if ':CFRZR:' -ncep_norm cfrzr_tmp.grb2 \
-if ':CSNOW:' -ncep_norm csnow_tmp.grb2 \
-if ':TCDC:' -ncep_norm tcdc_tmp.grb2 > /dev/null ", shell=True)
print("Return code for extracting and normalization is {}".format(return_code))

## extract all fields that are not accum and average
print("Extracting regular fields")
return_code = subprocess.call("cat raw/gfs*f???.grb2 | wgrib2 - -not '(:APCP:|:CFRZR:|:CSNOW:|:TCDC:)' -grib regular_tmp.grb2 > /dev/null ", shell=True)
print("Return code for extracting regular fields is {}".format(return_code))

## merge all back together
print("Concatenating")
return_code = subprocess.call("cat regular_tmp.grb2 apcp_tmp.grb2 cfrzr_tmp.grb2 csnow_tmp.grb2 tcdc_tmp.grb2 > concat_tmp.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))

## sort
print("Sorting") 
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -grib gfs_p25_{}.grb2 > /dev/null ".format(refhour), shell=True)
# return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -grib sorted_tmp.grb2 > /dev/null", shell=True)
print("Return code for sorting is {}".format(return_code))

## pack
# print("Packing")
# return_code = subprocess.call("wgrib2 sorted_tmp.grb2 -set_grib_type c3 -grib_out gfs_p25_{}.grb2 > /dev/null ".format(refhour), shell=True)
# print("Return code for packing is {}".format(return_code))


## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 gfs_p25_{}.grb2 -match_inv -unix_time > gfs_p25_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

## remove temporary files
print("Removing temporary files")
os.chdir("/home/david/xygrib/gfs25")
print ("new directory is {}".format(os.getcwd()))
griblist = glob.glob('*tmp*')
for grib in griblist:
	os.remove(grib)
	


## create 0.5 degree data and index it
print("Creating 0.5 degree data")
# return_code = subprocess.call("wgrib2 gfs_p25_{}.grb2 -set_grib_type same -new_grid_winds earth -new_grid ncep grid 230 gfs_p50_{}.grb2 > /dev/null ".format(refhour, refhour), shell=True)
return_code = subprocess.call("wgrib2 gfs_p25_{}.grb2 -new_grid_winds earth -new_grid ncep grid 230 gfs_p50_{}.grb2 > /dev/null ".format(refhour, refhour), shell=True)
print("Return code for new grid is {}".format(return_code))
print("Creating index file")
return_code = subprocess.call("wgrib2 gfs_p50_{}.grb2 -match_inv -unix_time > gfs_p50_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

## create 1.0 degree data and index it
print("Creating 1.0 degree data")
# return_code = subprocess.call("wgrib2 gfs_p25_{}.grb2 -set_grib_type same -new_grid_winds earth -new_grid ncep grid 3 gfs_1p0_{}.grb2 > /dev/null ".format(refhour, refhour), shell=True)
return_code = subprocess.call("wgrib2 gfs_p25_{}.grb2 -new_grid_winds earth -new_grid ncep grid 3 gfs_1p0_{}.grb2 > /dev/null ".format(refhour, refhour), shell=True)
print("Return code for new grid is {}".format(return_code))
print("Creating index file")
return_code = subprocess.call("wgrib2 gfs_1p0_{}.grb2 -match_inv -unix_time > gfs_1p0_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

if (debug):
	print("Debug ending before transfer and delete")
	sys.exit()
	
## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh gfs_???_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f gfs_???_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## transfer new files to webserver
# print("Transferring files to webserver")
# # return_code = subprocess.call("sudo mv -f gfs_???_{}.* /var/www/grbsrv/data/".format(refhour), shell=True)
# # return_code = subprocess.call("rsync -qz --remove-source-files -e ssh gfs_???_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
# return_code = subprocess.call("rsync -q --remove-source-files -e ssh gfs_???_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
# print("Return code for transferring is {}".format(return_code))


## remove downloaded files
os.chdir("/home/david/xygrib/gfs25/raw")
print ("new directory is {}".format(os.getcwd()))
griblist = glob.glob('gfs.0p25*.grb2')
for grib in griblist:
	os.remove(grib)

os.chdir("/home/david/xygrib")
tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
if (debug == False):
	print("updating status file")
	return_code = subprocess.call("sudo ./set_gfs_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
	print("Return code for updateing status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/gfs_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))


## done
print("\nProcessing GFS completed\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format((tend - tstart) / 60))
print("*******************************************************")

	
