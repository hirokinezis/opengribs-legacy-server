#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()
print("*******************************************************")
print("Started at %s") % datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=45)).strftime('%H:%M')

## array of vars to drive the download
icon = []
# icon.append({"name":"cape_con", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"clct", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"fi", "wc":"ICON_iko_pressure_level_elements"})
# icon.append({"name":"h_snow", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"hzerocl", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"pmsl", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"ps", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"relhum", "wc":"ICON_iko_pressure_level_elements"})
# icon.append({"name":"relhum_2m", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"t", "wc":"ICON_iko_pressure_level_elements"})
# icon.append({"name":"t_2m", "wc":"ICON_iko_single_level_elements"})
# # icon.append({"name":"td_2m", "wc":"ICON_iko_single_level_elements"})
# # icon.append({"name":"tmax_2m", "wc":"ICON_iko_single_level_elements"})
# # icon.append({"name":"tmin_2m", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"tot_prec", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"u", "wc":"ICON_iko_pressure_level_elements"})
icon.append({"name":"u_10m", "wc":"ICON_iko_single_level_elements"})
# icon.append({"name":"v", "wc":"ICON_iko_pressure_level_elements"})
icon.append({"name":"v_10m", "wc":"ICON_iko_single_level_elements"})
icon.append({"name":"vmax_10m", "wc":"ICON_iko_single_level_elements"})


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_icon_status_wip.sh %s " % etaTime, shell=True)
print("Return code for updating status file is %d" % return_code)
return_code = subprocess.call("rsync -q -e ssh /var/www/grbsrv/status/ico_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is %d" % return_code)

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/ubuntu/icon")
print "current directory is %s" % os.getcwd()

## just in case, delete any remaining files
griblist = glob.glob('*.*2')
for grib in griblist:
	os.remove(grib)

if (len(sys.argv) < 2):
	print "Refhour parameter missing"
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 3) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 3) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is %s" % refdate)

if (len(sys.argv) == 3) :
	debug = True
	
print "Refhour is %s" % refhour
print "Debug is ", debug

for f in icon:
	fname = f["name"]
	print "Processing field %s" % fname
	# chdir to field folder
	os.chdir(fname)
	print "CWD is now %s" % os.getcwd()

	if (debug == False):
		# clean old stuff
		print "Cleaning folder %s" % fname
		griblist = glob.glob('*.*2')
		for grib in griblist:
			os.remove(grib)
		
		# download field files
		wildCard = "{}*{}{}*.grib2.bz2".format(f["wc"], refdate, refhour)
		print "Downloading gribs for field %s" % fname
		return_code = subprocess.call("wget -q -r -l1 -np -nd https://opendata.dwd.de/weather/icon/global/grib/%s/%s/ -A '%s'  >/dev/null " 
			% (refhour, fname, wildCard), shell=True)
		print("Return code for wget is %d" % return_code)
		print("lBunziping downloaded files")
		return_code = subprocess.call("lbunzip2 *.bz2", shell=True)
		print("Return code for lbunzipping is %d" % return_code)
		
	# return to parent folder
	os.chdir('../')

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at %s") % datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')
print("Job took %f minutes") % ((tend - tstart) / 60)
print("*******************************************************")
	
