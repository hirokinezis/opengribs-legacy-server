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


os.chdir("/home/david/xygrib/ewam/")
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

for f in ewam:
	fname = f["name"]
	
	# concatination
	# prepare intermediate tmp file as post processing is needed for all wave fields
	target = "%s_tmp.grb2" % fname
	print("Concatenating raw files")	
	return_code = subprocess.call("cat %s/*.grib2 | wgrib2 - -set_grib_type simple -grib_out %s > /dev/null" % (fname, target), shell=True)
	print( "Cat return code is %d" % return_code )
	
	# post processing routine for all files to change lvl value
	return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=1 %s_tmp.grb2 %s.int.grb2" % (fname,fname) , shell=True)
	print("Return code for grib_set is {}".format(return_code))
	
	# delete the tmp file
	return_code = subprocess.call("rm -f *tmp*", shell=True)
	print( "Delete return code is {}".format(return_code))
		

## merge all back together
print("Concatenating intermediate files")
return_code = subprocess.call("cat *.int.grb2 > concat_tmp.grb2", shell=True)
print("Return code for concatenation is {}".format(return_code))

## remove temporary files
print("Removing intermediate files")
griblist = glob.glob('*int*')
for grib in griblist:
	os.remove(grib)

## sort
print("Sorting") 
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -grib ewam_p05_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is {}".format(return_code))

## remove tmp file
os.remove("concat_tmp.grb2")

## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 ewam_p05_{}.grb2 -match_inv -unix_time > ewam_p05_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is {}".format(return_code))


## Transfer stuff
## transfer all new files to local data folder and inventory file to grbsrv/data
return_code = subprocess.call("rsync -q -e ssh ewam_p05_{}.inv ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("moving files to local data folder")
return_code = subprocess.call("mv -f ewam_p05_{}.* ../remote/data/".format(refhour), shell=True)
print("Return code for moving is {}".format(return_code))

# ## move new files to webserver
# print("moving files to webserver")
# # return_code = subprocess.call("sudo mv -f ewam_p05*.* /var/www/grbsrv/data/", shell=True)
# return_code = subprocess.call("rsync -q --remove-source-files -e ssh ewam_p05_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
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
# return_code = subprocess.call("sudo chown www-data:www-data /var/www/grbsrv/data/ewam*.*", shell=True)
# print("Return code for chown is {}".format(return_code))

## remove downloaded files
print("Removing raw download files")
return_code = subprocess.call("find . -type f -name '*.*2' -delete", shell=True)
print("Return code for deleting raw files is {}".format(return_code))

os.chdir("/home/david/xygrib/")
tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_ewam_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ewa_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

## done
print("\nProcessing complete\n")
print("Ended at {}".format(updateTime))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")

	
