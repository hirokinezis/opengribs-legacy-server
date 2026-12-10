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

## array of vars to drive the processing


os.chdir("/home/david/xygrib/ecmwf/")
print ("current directory is {}".format(os.getcwd()))

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 8 hrs later 
## thus if current hour UTC is less than (refhour + 8) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 8) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
	statusRefDate = "%s - %s UTC" %  (datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d'), refhour)
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')
	statusRefDate = "%s - %s UTC" %  ((datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), refhour)


if (len(sys.argv) == 3) :
	debug = True
	
print ("Refdate is {}".format(refdate))
print ("Refhour is {}".format(refhour))
print ("Debug is ", debug)


## process the downloaded files

# concatination
print("Concatenating raw files")	
return_code = subprocess.call("cat raw/*.bin | wgrib2 - -set_grib_type simple -grib_out concat_tmp.grb2 > /dev/null", shell=True)
print( "Cat return code is %d" % return_code )


## change parameterNumber to one xygrib can work with
# print("Seting to PRMSL") 
# return_code = subprocess.call("grib_set -s parameterNumber=1 -w parameterCategory=3,parameterNumber=0 concat_tmp.grb2 prmsl_tmp.grb2", shell=True)
# print("Return code for setting prmsl is {}".format(return_code))

## sort
print("Sorting") 
# return_code = subprocess.call("wgrib2 prmsl_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i prmsl_tmp.grb2 -grib ecmwf_p50_{}.grb2 > /dev/null ".format(refhour), shell=True)
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -grib ecmwf_p50_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

## remove tmp file
if (not debug):
	os.remove("concat_tmp.grb2")
	# os.remove("prmsl_tmp.grb2")

## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 ecmwf_p50_{}.grb2 -match_inv -unix_time > ecmwf_p50_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))


## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh ecmwf_p50_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f ecmwf_p50_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## move new files to webserver
# if (not debug):
	# print("moving files to webserver")
	# # return_code = subprocess.call("sudo mv -f ecmwf_p50*.* /var/www/grbsrv/data/", shell=True)
	# return_code = subprocess.call("rsync -q --remove-source-files -e ssh ecmwf_p50_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
	# print("Return code for transferring is {}".format(return_code))

## remove downloaded files
if (not debug):
	print("Removing raw download files")
	return_code = subprocess.call("find . -type f -name '*.bin' -delete", shell=True)
	print("Return code for deleting raw files is {}".format(return_code))

os.chdir("/home/david/xygrib/")
tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
if (not debug):
	print("updating status file")
	return_code = subprocess.call("sudo ./set_ecmwf_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ecm_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")

	
