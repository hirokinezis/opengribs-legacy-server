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
fields = []
fields.append({"name":"cape_ml", "post": "cape_ml"})
fields.append({"name":"clct", "post": ""})
fields.append({"name":"h_snow", "post": ""})
fields.append({"name":"pmsl", "post": ""})
fields.append({"name":"relhum_2m", "post": ""})
fields.append({"name":"t_2m", "post": ""})
fields.append({"name":"tot_prec", "post": ""})
fields.append({"name":"u_10m", "post": ""})
fields.append({"name":"v_10m", "post": ""})
fields.append({"name":"vmax_10m", "post": ""})


os.chdir("/home/david/xygrib/icon_eu/")
print ("current directory is {}".format(os.getcwd()))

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

for f in fields:
	fname = f["name"]
	
	# concatination
	# target = "%s.int.grb2" % fname
	print("Post processing needed for {}".format(f["post"])) 
	if (f["post"] == ""):
		target = "%s.int.grb2" % fname
	else:
		target = "%s_tmp.grb2" % fname
	
	print ("Concatinating field {}".format(fname))
	return_code = subprocess.call("cat {}/*.grib2 > {}".format(fname, target), shell=True)
	print ("Cat return code is {}".format(return_code))
	if (f["post"] == "cape_ml"):
		return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=1 cape_ml_tmp.grb2 cape_ml.int.grb2" , shell=True)
		print("Return code for grib_set is {}".format(return_code))
		
	# delete the tmp file
	return_code = subprocess.call("rm -f *tmp*", shell=True)
	print( "Delete return code is {}".format(return_code))
	

## merge all back together
print("Concatenating intermediate files")
return_code = subprocess.call("cat *.int.grb2 > concat_tmp.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))

## remove intermediate files
if (not debug) :
	print("Removing intermediate files")
	griblist = glob.glob('*.int.*')
	for grib in griblist:
		os.remove(grib)

## sort
print("Sorting") 
# return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -set_grib_type c3 -grib_out icon_eu_p06_{}.grb2 > /dev/null ".format(refhour), shell=True)
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -set_grib_type s -grib_out icon_eu_p06_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

## remove tmp file
if (not debug) :
	os.remove("concat_tmp.grb2")

## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 icon_eu_p06_{}.grb2 -match_inv -unix_time > icon_eu_p06_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))



## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh icon_eu_p06_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f icon_eu_p06_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## transfer new files to webserver
# if (not debug) :
	# print("transferring files to webserver")
	# # return_code = subprocess.call("sudo mv -f icon_p25_{}.* /var/www/grbsrv/data/".format(refhour), shell=True)
	# return_code = subprocess.call("rsync -q --remove-source-files -e ssh icon_eu_p06_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
	# print("Return code for transferring is {}".format(return_code))


## remove downloaded files
if (not debug) :
	print("Removing raw download files")
	return_code = subprocess.call("find . -type f -name '*.*2' -delete", shell=True)
	print("Return code for deleting raw files is {}".format(return_code))

## return to home directory
os.chdir("/home/david/xygrib")

tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
if (not debug) :
	print("updating status file")
	return_code = subprocess.call("sudo ./set_icon_eu_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ice_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")

	
