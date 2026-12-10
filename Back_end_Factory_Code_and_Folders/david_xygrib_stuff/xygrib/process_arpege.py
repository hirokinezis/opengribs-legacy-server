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
os.chdir("/home/david/xygrib/arpege/")
print ("current directory is {}".format(os.getcwd()))

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 4) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 3) % 24 ) :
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
# extract tprate normalize and convert to apcp
print("Extracting and normalizing tprate")
return_code = subprocess.call("cat raw/arp_SP1*.grb2 | wgrib2 - -match '(:TPRATE:)' -ncep_norm tprate.tmp.grb2 > /dev/null ", shell=True)
print("Return code for extracting and normalization is {}".format(return_code))

print("Converting field to APCP")
return_code = subprocess.call("grib_set -s parameterNumber=8 tprate.tmp.grb2 apcp.tmp.grb2", shell=True)
print("Return code for converting to APCP is {}".format(return_code))

## extract all other fields that are needed and do required conversions
print("Extracting SP1 required fields")
return_code = subprocess.call("cat raw/arp_SP1*.grb2 | wgrib2 - -not '(:WDIR:|:WIND:|:TPRATE:|:UGUST:|:VGUST:|:SNOM:|:DSWRF:)' -grib SP1_tmp1.grb2 > /dev/null ", shell=True)
print("Return code for extracting other  fields is {}".format(return_code))

# PRESS to PRMSL
print("Converting PRES to PRMSL")
return_code = subprocess.call("grib_set -s parameterNumber=1 -w parameterNumber=0,parameterCategory=3 SP1_tmp1.grb2 SP1_tmp2.grb2", shell=True)
print("Return code for converting to PRMSL is {}".format(return_code))

# TCDC to level 10
print("Setting TCDC to entire atm")
return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=10 -w parameterNumber=1,parameterCategory=6 SP1_tmp2.grb2 SP1_tmp3.grb2", shell=True)
print("Return code for changing TCDC level is {}".format(return_code))

# concatenate SP1 stuff
print("Concatenating SP1 stuff")
return_code = subprocess.call("cat SP1_tmp3.grb2 apcp.tmp.grb2 > SP1.intmdt.grb2", shell=True)
print("Return code for concatination {}".format(return_code))

## handle SP2 package
# extract pres and cape
print("Extracting pres sfc and cape")
return_code = subprocess.call("cat raw/arp_SP2*.grb2 | wgrib2 - -match '(:PRES:|:CAPE:)' -grib SP2.intmdt.grb2 > /dev/null ", shell=True)
print("Return code for extracting and normalization is {}".format(return_code))

## handle the IP1 altitude package
# remove uneeded altitudes
print("Concatenating and removing undeeded altitudes")
return_code = subprocess.call("cat raw/arp_IP1*.grb2 | wgrib2 - -not '(:10 mb:|:20 mb:|:30 mb:|:50 mb:|:70 mb:|:150 mb:|:175 mb:|:225 mb:|:250 mb:|:275 mb:|:350 mb:|:450 mb:)' -grib IP1.tmp.grb2 > /dev/null ", shell=True)
print("Return code concatenating and extracting is {}".format(return_code))

# remove GP from IP1.tmp.grb2 and keep the rest in tmp2
print("removing GP from tmp2")
return_code = subprocess.call("wgrib2 IP1.tmp.grb2 -not '(:GP:)' -grib IP1.tmp2.grb2 > /dev/null ", shell=True)
print("Return code for removing GP is {}".format(return_code))

# create a single parameter file with GP alone from tmp in tmp3
print("Splitting off GP to tmp3")
return_code = subprocess.call("wgrib2 IP1.tmp.grb2 -match '(:GP:)' -grib IP1.tmp3.grb2 > /dev/null ", shell=True)
print("Return code for extracting GP is {}".format(return_code))

# transform geopotential to geopotential height tmp3 to tmp5
return_code = subprocess.call("cdo -s -f grb2 expr,'z=z/9.80665' IP1.tmp3.grb2 IP1.tmp4.grb2" , shell=True)
print("Return code for cdo conversion of gp to hgt is {}".format(return_code))
return_code = subprocess.call("grib_set -s parameterNumber=5 -w parameterNumber=4 IP1.tmp4.grb2 IP1.tmp5.grb2" , shell=True)
print("Return code for grib_set gp to hgt is {}".format(return_code))

# merge IP1 files (to now include HGT)
print("Merging IP1 files")
return_code = subprocess.call("cat IP1.tmp2.grb2 IP1.tmp5.grb2 > IP1.intmdt.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))

## merge and sort
print("Merging final")
return_code = subprocess.call("cat *.intmdt.grb2 > full.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))
print("Sorting and repacking --- slow......") 
return_code = subprocess.call("wgrib2 full.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i full.grb2 -set_grib_type c3 -grib_out arpege_p50_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

#  index
print("indexing")
return_code = subprocess.call("wgrib2 arpege_p50_{}.grb2 -match_inv -unix_time > arpege_p50_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))

## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh arpege_p50_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f arpege_p50_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## transfer new files to webserver
# print("moving files to webserver")
# # return_code = subprocess.call("sudo mv -f arpege_p50_{}.* /var/www/grbsrv/data/".format(refhour), shell=True)
# return_code = subprocess.call("rsync -q --remove-source-files -e ssh arpege_p50_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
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
# return_code = subprocess.call("sudo chown www-data:www-data /var/www/grbsrv/data/arp*.*", shell=True)
# print("Return code for chown is {}".format(return_code))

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
return_code = subprocess.call("sudo ./set_arpege_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/arp_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")

	


