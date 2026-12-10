#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()

debug = False
return_code = 0

print("*******************************************************")
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=130)).strftime('%H:%M')

## array of vars to drive the download
icon = []
icon.append({"name":"cape_ml", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"clct", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"fi", "wc":"icon_global_icosahedral_pressure-level"})
icon.append({"name":"h_snow", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"hzerocl", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"pmsl", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"ps", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"relhum", "wc":"icon_global_icosahedral_pressure-level"})
icon.append({"name":"relhum_2m", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"t", "wc":"icon_global_icosahedral_pressure-level"})
icon.append({"name":"t_2m", "wc":"icon_global_icosahedral_single-level"})
# icon.append({"name":"td_2m", "wc":"icon_global_icosahedral_single-level"})
# icon.append({"name":"tmax_2m", "wc":"icon_global_icosahedral_single-level"})
# icon.append({"name":"tmin_2m", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"tot_prec", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"u", "wc":"icon_global_icosahedral_pressure-level"})
icon.append({"name":"u_10m", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"v", "wc":"icon_global_icosahedral_pressure-level"})
icon.append({"name":"v_10m", "wc":"icon_global_icosahedral_single-level"})
icon.append({"name":"vmax_10m", "wc":"icon_global_icosahedral_single-level"})


## update status file
if (not debug):
	print("updating status file")
	return_code = subprocess.call("sudo ./set_icon_status_wip.sh %s " % etaTime, shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/ico_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))

# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/icon")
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
## thus if current hour UTC is less than (refhour + 3) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 3) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print("Debug is {}".format(debug))

for f in icon:
	fname = f["name"]
	print("Preparing download for field {}".format(fname))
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
	# wildCard = "{}*{}{}*.grib2.bz2".format(f["wc"], refdate, refhour)
	print("Downloading gribs for field {}".format( fname))
	x = ( 3 if fname == "vmax_10m" else 0)
	for i in range(x,181,3):
		wildCard = "{}*{}{}_{:03d}*.grib2.bz2".format(f["wc"], refdate, refhour, i)
		# rc = subprocess.call("wget --no-check-certificate -q -r -l1 -np -nd https://opendata.dwd.de/weather/nwp/icon/grib/%s/%s/ -A '%s'  >/dev/null " 
			# % (refhour, fname, wildCard), shell=True)
		rc = subprocess.call("wget --no-check-certificate -q -r -l1 -np -nd https://opendata.dwd.de/weather/nwp/icon/grib/%s/%s/ -A '%s'  >/dev/null " 
			% (refhour, fname, wildCard), shell=True)
		return_code += rc
	print("Return aggregate code for wget is {}".format(return_code))
	print("Bunziping downloaded files")
	return_code = subprocess.call("lbunzip2 *.bz2", shell=True)
	print("Return code for lbunzipping is {}".format(return_code))
		
	# return to parent folder
	os.chdir('../')

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")
	
