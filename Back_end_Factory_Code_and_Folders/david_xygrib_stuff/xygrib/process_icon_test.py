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

debug = False
# print sys.argv
# print len(sys.argv)

## array of vars to drive the processing
fields = []
# fields.append({"name":"cape_con", "post": ""})
# fields.append({"name":"clct", "post": "clct"})
# fields.append({"name":"fi", "post": "fi"})
# fields.append({"name":"h_snow", "post": ""})
# fields.append({"name":"hzerocl", "post": ""})
# fields.append({"name":"pmsl", "post": ""})
# fields.append({"name":"ps", "post": ""})
# fields.append({"name":"relhum", "post": ""})
# fields.append({"name":"relhum_2m", "post": ""})
# fields.append({"name":"t", "post": ""})
# fields.append({"name":"t_2m", "post": ""})
# # fields.append({"name":"td_2m", "post": ""})
# # fields.append({"name":"tmax_2m", "post": ""})
# # fields.append({"name":"tmin_2m", "post": ""})
# fields.append({"name":"tot_prec", "post": "tot_prec"})
# fields.append({"name":"u", "post": ""})
fields.append({"name":"u_10m", "post": ""})
# fields.append({"name":"v", "post": ""})
fields.append({"name":"v_10m", "post": ""})
fields.append({"name":"vmax_10m", "post": ""})


os.chdir("/home/ubuntu/icon/")
print "current directory is %s" % os.getcwd()

if (len(sys.argv) < 2):
	print "Refhour parameter missing"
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

print("Refdate is %s" % refdate)

if (len(sys.argv) == 3) :
	debug = True
	
print "Refhour is %s" % refhour
print "Debug is ", debug


## process the downloaded files

for f in fields:
	fname = f["name"]
	
	# remap to lat lon grid (only for f000, f003, f006...
	x = ( 3 if fname == "vmax_10m" else 0)
	return_code = 0
	tgtGrid = "/home/ubuntu/cdo_icon_remap/target_grid_world_025.txt"
	weightFile = "/home/ubuntu/cdo_icon_remap/weights_icogl2world_025.nc"
	
	print ("Remapping {}".format(fname))
	for i in xrange(x,181,3):
		rc = subprocess.call("cdo -s -f grb2 remap,{},{} {}/*_{:03d}.grib2  {}/remapped_{:03d}.grib2".format(tgtGrid, weightFile, fname, i, fname, i), shell=True)
		return_code += rc
		if (fname == "vmax_10m") :
			rc = subprocess.call("grib_set -s tablesVersion=19,localTablesVersion=1,indicatorOfUnitForTimeRange=0,forecastTime={},lengthOfTimeRange=180 {}/remapped_{:03d}.grib2 {}/fixed_{:03d}.grib2".format((i*60)-180, fname, i, fname, i), shell=True)
			return_code += rc
		
	print( "Remap aggregate return code for %s is %d" % (fname, return_code) )

	# concatination
	# prepare intermediate tmp file if post processing is needed
	print("Post processing needed for %s" % f["post"])
	if (f["post"] == ""):
		target = "%s.int.grb2" % fname
	else:
		target = "%s_tmp.grb2" % fname
	
	print ("Concatinating field {}".format(fname))
	if (fname == "vmax_10m") :
		return_code = subprocess.call("cat {}/fixed*.grib2 > {}".format(fname, target), shell=True)
	else:
		return_code = subprocess.call("cat {}/remapped*.grib2 > {}".format(fname, target), shell=True)
	
	print ("Cat return code is {}".format(return_code))
	
		
	# specific post processing routines
	if (f["post"] == "clct"):
		return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=10 clct_tmp.grb2 clct.int.grb2" , shell=True)
		print("Return code for grib_set is %d" % return_code)
	elif (f["post"] == "fi"):
		return_code = subprocess.call("cdo -s -f grb2 expr,'z=z/9.80665' fi_tmp.grb2 fi_tmp2.grb2" , shell=True)
		print("Return code for cdo conversion of gp to hgt is %d" % return_code)
		return_code = subprocess.call("grib_set -s parameterNumber=5  fi_tmp2.grb2 fi.int.grb2" , shell=True)
		print("Return code for grib_set gp to hgt is %d" % return_code)
	elif (f["post"] == "tot_prec"):
		return_code = subprocess.call("grib_set -s parameterNumber=8 tot_prec_tmp.grb2 tot_prec_tmp2.grb2" , shell=True)
		print("Return code for tot_prec grib_set is %d" % return_code)
		return_code = subprocess.call("wgrib2 tot_prec_tmp2.grb2 -ncep_norm tot_prec.int.grb2 >/dev/null" , shell=True)
		print("Return code for tot_prec wgrib2 is %d" % return_code)
		
		
		
		
		
	# delete the tmp file
	# return_code = subprocess.call("rm -f *tmp*", shell=True)
	# print( "Delete return code is %d" % return_code)

		

## merge all back together
print("Concatenating intermediate files")
return_code = subprocess.call("cat *.int.grb2 > concat_tmp.grb2", shell=True)
print("Return code for concatenation is %d" % return_code)




## remove intermediate files
# print("Removing intermediate files")
# griblist = glob.glob('*.int.*')
# for grib in griblist:
	# os.remove(grib)

## sort
print("Sorting") 
# return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -set_grib_type c3 -grib_out icon_p25_{}.grb2 > /dev/null ".format(refhour), shell=True)
return_code = subprocess.call("wgrib2 concat_tmp.grb2 | sort -t: -k3,3 -k6n,6 -k5,5 -k4,4 | wgrib2 -i concat_tmp.grb2 -set_grib_type s -grib_out icon_p25_{}.grb2 > /dev/null ".format(refhour), shell=True)
print("Return code for sorting is %d" % return_code)

## remove tmp file
# os.remove("concat_tmp.grb2")

## create inventory to be used as index
print("Creating index file")
return_code = subprocess.call("wgrib2 icon_p25_{}.grb2 -match_inv -unix_time > icon_p25_{}.inv".format(refhour, refhour), shell=True)
print("Return code for indexing is %d" % return_code)

sys.exit(0)



## transfer new files to webserver
print("transferring files to webserver")
# return_code = subprocess.call("sudo mv -f icon_p25_{}.* /var/www/grbsrv/data/".format(refhour), shell=True)
return_code = subprocess.call("rsync -qz --remove-source-files -e ssh icon_p25_{}.* ubuntu@opengribs:/var/www/grbsrv/data/".format(refhour), shell=True)
print("Return code for transferring is %d" % return_code)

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
# return_code = subprocess.call("sudo chown www-data:www-data /var/www/grbsrv/data/icon*.*", shell=True)
# print("Return code for chown is %d" % return_code)

## remove downloaded files
print("Removing raw download files")
return_code = subprocess.call("find . -type f -name '*.*2' -delete", shell=True)
print("Return code for deleting raw files is %d" % return_code)

## return to home directory
os.chdir("/home/ubuntu")

tend = time.time()
updateTime = datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')

## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_icon_status_new.sh '%s' '%s' '%s' " %(refhour, statusRefDate, updateTime), shell=True)
print("Return code for updating status file is %d" % return_code)
return_code = subprocess.call("rsync -qz -e ssh /var/www/grbsrv/status/ico_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is %d" % return_code)

## done
print("\nProcessing complete\n")
print("Ended at %s") % updateTime
print("Job took %f minutes") % ((tend - tstart) / 60)
print("*******************************************************")

	
