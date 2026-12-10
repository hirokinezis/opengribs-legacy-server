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
os.chdir("/home/david/xygrib/arpege_eu/")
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
print("Debug is {}".format(debug))


## process the downloaded files

## handle SP1 package

## extract all other fields that are needed and do required conversions
print("Extracting SP1 required fields")
return_code = subprocess.call("cat raw/arp_SP1*.grb2 | wgrib2 - -not '(:WDIR:|:WIND:|:UGUST:|:VGUST:|:SNOM:|:DSWRF:)' -grib SP1.intmdt.grb2 > /dev/null ", shell=True)
print("Return code for extracting other  fields is {}".format(return_code))


# ## handle SP2 package
# # extract cape
# print("Extracting cape")
# return_code = subprocess.call("cat raw/arp_SP2*.grb2 | wgrib2 - -match '(:CAPE:)' -grib SP2.intmdt.grb2 > /dev/null ", shell=True)
# print("Return code for extracting and normalization is {}".format(return_code))


## merge and sort
print("Merging final")
return_code = subprocess.call("cat *.intmdt.grb2 > full.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))
print("Sorting and repacking --- slow......") 
return_code = subprocess.call("wgrib2 full.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i full.grb2 -set_grib_type c3 -grib_out arpege_eu_p10_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

#  index
print("indexing")
return_code = subprocess.call("wgrib2 arpege_eu_p10_{}.grb2 -match_inv -unix_time > arpege_eu_p10_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh arpege_eu_p10_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f arpege_eu_p10_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## transfer new files to webserver
# print("moving files to webserver")
# return_code = subprocess.call("rsync -q --remove-source-files -e ssh arpege_eu_p10_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
# print("Return code for transferring is {}".format(return_code))


## remove downloaded files
print("Removing raw download files")
return_code = subprocess.call("find . -type f -name '*.*2' -delete", shell=True)
print("Return code for deleting raw files is {}".format(return_code))

## return to home directory
os.chdir("/home/david/xygrib")

tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_arpege_eu_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/are_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")

	


