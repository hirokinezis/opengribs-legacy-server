#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime

tstart = time.time()
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))

debug = False
# print sys.argv
# print len(sys.argv)
print ("current directory is {}".format(os.getcwd()))

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
print("Refdate is {}".format(refdate))

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print("Debug is {}".format(debug))

fields = []
fields.append({"name":"cape_con", "post": ""})
fields.append({"name":"clct", "post": "clct"})
fields.append({"name":"pmsl", "post": ""})
fields.append({"name":"relhum_2m", "post": ""})
fields.append({"name":"t_2m", "post": ""})
fields.append({"name":"tot_prec", "post": "tot_prec"})
fields.append({"name":"u_10m", "post": ""})
fields.append({"name":"v_10m", "post": ""})
fields.append({"name":"vmax_10m", "post": ""})

ewam = []
ewam.append({"name":"swh"})
ewam.append({"name":"mdww"})
ewam.append({"name":"shww"})
ewam.append({"name":"mpww"})
ewam.append({"name":"mdts"})
ewam.append({"name":"shts"})
ewam.append({"name":"mpts"})


cuts = []
cuts.append({"name":"Adriatic", "folder":"adriatic", "W":12, "E":20, "S":40.8, "N":46.6, "has_sea":True})
cuts.append({"name":"Aegean", "folder":"aegean", "W":20, "E":30, "S":35.7, "N":42, "has_sea":True})
cuts.append({"name":"Baleares", "folder":"baleares", "W":-1, "E":6, "S":38, "N":44, "has_sea":True})
cuts.append({"name":"Crete", "folder":"crete", "W":20, "E":30, "S":30.7, "N":38, "has_sea":True})
cuts.append({"name":"Crusade", "folder":"crusade", "W":26.75, "E":37, "S":26.75, "N":37.4, "has_sea":True})
cuts.append({"name":"Ionian", "folder":"ionian", "W":16, "E":24, "S":34.8, "N":42, "has_sea":True})
cuts.append({"name":"Malaga", "folder":"malaga", "W":-8, "E":1, "S":34, "N":40, "has_sea":True})
cuts.append({"name":"Riviera", "folder":"riviera", "W":0, "E":10, "S":40, "N":44.5, "has_sea":True})
cuts.append({"name":"Sardinia", "folder":"sardinia", "W":6, "E":13, "S":38, "N":44.7, "has_sea":True})
cuts.append({"name":"Sicily", "folder":"sicily", "W":10, "E":18, "S":35, "N":42, "has_sea":True})
cuts.append({"name":"Tunisia", "folder":"tunisia", "W":6, "E":13, "S":32, "N":39, "has_sea":True})
cuts.append({"name":"Portugal", "folder":"portugal", "W":-12.1, "E":-4.7, "S":35.2, "N":45.1, "has_sea":True})
cuts.append({"name":"Biscay", "folder":"biscay", "W":-10, "E":0, "S":42.7, "N":49.1, "has_sea":True})
cuts.append({"name":"Channel", "folder":"channel", "W":-6.6, "E":3, "S":47.25, "N":52.7, "has_sea":True})
cuts.append({"name":"Ireland", "folder":"ireland", "W":-11.25, "E":-2.1, "S":49.8, "N":56.4, "has_sea":True})
cuts.append({"name":"Scotland", "folder":"scotland", "W":-8.45, "E":0, "S":54.7, "N":61.3, "has_sea":True})
cuts.append({"name":"North_Sea_SW", "folder":"north_sea_sw", "W":-2, "E":4, "S":50, "N":56.4, "has_sea":True})
cuts.append({"name":"North_Sea_NW", "folder":"north_sea_nw", "W":-4.6, "E":2, "S":55.15, "N":61.35, "has_sea":True})
cuts.append({"name":"North_Sea_SE", "folder":"north_sea_se", "W":2, "E":10.2, "S":50.5, "N":56.7, "has_sea":True})
cuts.append({"name":"North_Sea_NE", "folder":"north_sea_ne", "W":1, "E":8.5, "S":56, "N":60, "has_sea":True})
cuts.append({"name":"Denmark", "folder":"denmark", "W":5.8, "E":14, "S":53, "N":60, "has_sea":True})
cuts.append({"name":"Baltic_South", "folder":"baltic_south", "W":13, "E":22, "S":52.5, "N":59, "has_sea":True})
cuts.append({"name":"Baltic_Centre", "folder":"baltic_centre", "W":16, "E":23, "S":58, "N":63.2, "has_sea":True})
cuts.append({"name":"Baltic_East", "folder":"baltic_east", "W":21, "E":31.5, "S":56.4, "N":61.7, "has_sea":True})
cuts.append({"name":"Baltic_North", "folder":"baltic_north", "W":17, "E":26, "S":62, "N":66.8, "has_sea":True})
cuts.append({"name":"Black_Sea_W", "folder":"black_sea_w", "W":26.5, "E":36, "S":40, "N":47.5, "has_sea":True})
cuts.append({"name":"Black_Sea_E", "folder":"black_sea_e", "W":34, "E":43, "S":40, "N":48, "has_sea":True})



# clean previous production
os.chdir("/home/david/xygrib/icon/cuts")
print "new directory is %s" % os.getcwd()
griblist = glob.glob('*.grb2')
for grib in griblist:
	os.remove(grib)

## process icon atomspheric fields and crops
	
os.chdir("/home/david/xygrib/icon/download")
print "CWD is %s" % os.getcwd()
griblist = glob.glob('*.grb2')
for grib in griblist:
	os.remove(grib)
	
for f in fields:
	fname = f["name"]
	print("Processing field {}".format(fname))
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
		print("Downloading gribs for field {}".format( fname))
		return_code = subprocess.call("wget -r -l1 -np -nd https://opendata.dwd.de/weather/icon/eu_nest/grib/%s/%s/ -A '*%s%s*.bz2'  >/dev/null 2>&1" 
			% (refhour, fname, refdate, refhour), shell=True)
		print("Return code for wget is {}".format(return_code))
		print("Bunziping downloaded files")
		return_code = subprocess.call("bunzip2 *.bz2", shell=True)
		print("Return code for bunzipping is {}".format(return_code))
		
		
	# now commence processing files
	
	# concatination
	# prepare intermediate tmp file if post processing is needed
	print("Post processing needed for %s" % f["post"])
	if (f["post"] == ""):
		target = "%s.grb2" % fname
	else:
		target = "%s_tmp.grb2" % fname
		
	return_code = subprocess.call("cat *.grib2 > ../%s" % target, shell=True)
	print( "Cat return code is %d" % return_code )
	
	# return to parent folder
	os.chdir('../')
	
	# specific post processing routines
	if (f["post"] == "clct"):
		return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=10 clct_tmp.grb2 clct.grb2" , shell=True)
		print("Return code for grib_set is {}".format(return_code))
	elif (f["post"] == "tot_prec"):
		return_code = subprocess.call("grib_set -s parameterNumber=8 tot_prec_tmp.grb2 tot_prec_tmp2.grb2" , shell=True)
		print("Return code for tot_prec grib_set is {}".format(return_code))
		return_code = subprocess.call("wgrib2 tot_prec_tmp2.grb2 -ncep_norm tot_prec.grb2 >/dev/null 2>&1" , shell=True)
		print("Return code for tot_prec wgrib2 is {}".format(return_code))
		
	
	# cropping
	for c in cuts:
		cname = c["name"]
		cfolder = c["folder"]
		print("Cropping %s" % cname)
		return_code = subprocess.call("wgrib2 -set_grib_type c3 %s.grb2 -small_grib %f:%f %f:%f   ../cuts/%s/%s_%s.grb2  >/dev/null 2>&1" 
			% (fname, c["W"],c["E"],c["S"],c["N"],cfolder,cname, fname ), shell=True)
		print("Crop return code is {}".format(return_code))
		
## process EWAM wave fields and crops
# change cwd to ewam
os.chdir("/home/david/xygrib/icon/ewam")
print "CWD is %s" % os.getcwd()
griblist = glob.glob('*.grb2')
for grib in griblist:
	os.remove(grib)

for f in ewam:
	fname = f["name"]
	print("Processing field {}".format(fname))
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
		print("Downloading gribs for field {}".format( fname))
		return_code = subprocess.call("wget -r -l1 -np -nd https://opendata.dwd.de/weather/maritime/wave_models/ewam/grib/%s/%s/ -A '*%s%s*.bz2'  >/dev/null 2>&1" 
			% (refhour, fname, refdate, refhour), shell=True)
		print("Return code for wget is {}".format(return_code))
		print("Bunziping downloaded files")
		return_code = subprocess.call("bunzip2 *.bz2", shell=True)
		print("Return code for bunzipping is {}".format(return_code))
		
		
	# now commence processing files
	
	# concatination
	# prepare intermediate tmp file as post processing is needed for all wave fields
	target = "%s_tmp.grb2" % fname
		
	return_code = subprocess.call("cat *.grib2 > ../%s" % target, shell=True)
	print( "Cat return code is %d" % return_code )
	
	# return to parent folder
	os.chdir('../')
	
	# post processing routine for all files to change lvl value
	return_code = subprocess.call("grib_set -s typeOfFirstFixedSurface=1 %s_tmp.grb2 %s.grb2" % (fname,fname) , shell=True)
	print("Return code for grib_set is {}".format(return_code))

		
	
	# cropping
	for c in cuts:
		cname = c["name"]
		cfolder = c["folder"]
		print("Cropping %s" % cname)
		return_code = subprocess.call("wgrib2 -set_grib_type jpeg %s.grb2 -small_grib %f:%f %f:%f   ../cuts/%s/%s_%s.grb2  >/dev/null 2>&1" 
			% (fname, c["W"],c["E"],c["S"],c["N"],cfolder,cname, fname ), shell=True)
		print("Crop return code is {}".format(return_code))

		
## do final file build
# filestr = os.listdir('/home/david/xygrib/icon/download/pmsl')[0]
# refdate = filestr[-20:-12]
# refcycle = filestr[-12:-10]
print("Refdate is %s and refcycle is %s" % (refdate, refhour))

os.chdir("../cuts")
print("Current Working Directory is %s" % os.getcwd())

for c in cuts:
	cname = c["name"]
	cfolder = c["folder"]
	os.chdir("../cuts")
	print("Current Working Directory is %s" % os.getcwd())
	finalname = "%s_ICON_EU_EWAM_%s-%s.grb2" % (cname, refdate, refhour)
	print("Doing final build for %s" % cname)
	return_code = subprocess.call("cat %s/*.grb2 > %s" % (cfolder, finalname), shell=True)
	print("Cat return code is %d" %return_code)
	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
	
		
	
	

