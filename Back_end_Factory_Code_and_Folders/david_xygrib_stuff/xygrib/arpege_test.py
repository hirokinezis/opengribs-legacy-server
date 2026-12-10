#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime
import random

tstart = time.time()
print("Started at %s") % datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=20)).strftime('%H:%M')

## arrays of vars to drive the download
package = []
package.append({"name":"SP1"})
package.append({"name":"SP2"})
package.append({"name":"IP1"})

fcstTimes = []
fcstTimes.append({"name":"00H24H"})
fcstTimes.append({"name":"27H48H"})
fcstTimes.append({"name":"51H72H"})
fcstTimes.append({"name":"75H102H"})
fcstTimes.append({"name":"105H114H"})


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_arpege_status_wip.sh %s " % etaTime, shell=True)
print("Return code for status file is %d" % return_code)

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/ubuntu/arpege/raw")
print "current directory is %s" % os.getcwd()

## just in case, delete any remaining files
# griblist = glob.glob('*.*')
# for grib in griblist:
	# os.remove(grib)

if (len(sys.argv) < 2):
	print "Refhour parameter missing"
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 4) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 4) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d')
else :
	refdate = (datetime.datetime.fromfcsttstamp(tstart) - datetime.timedelta(days=1)).strftime('%Y-%m-%d')

print("Refdate is %s" % refdate)	
print "Refhour is %s" % refhour
mfToken = os.environ.get("METEOFRANCE_API_TOKEN", "")

# for p in package:
	# pname = p["name"]
	# print "Downloading package %s ======================================" % pname

	# for f in fcstTimes:
		# fcst = f["name"]
		# # download package files
		# print "Downloading gribs for fcstTimes %s ------" % fcst
		# outfile = "arp_{}_{}_{}.grb2".format(pname, fcst, refhour)
		# url = "'http://dcpc-nwp.meteo.fr/services/PS_GetCache_DCPCPreviNum?token={}&model=ARPEGE&format=grib2&grid=0.5&grid2=0.5&package={}&time={}&referencetime={}T{}%3A00%3A00Z'".format(mfToken, pname, fcst, refdate, refhour)
		
		# for x in range(1, 21) :
			# return_code = subprocess.call("wget -q -c --show-progress {} -O {}".format(url, outfile ), shell=True)
			# print("WGET return code is {}".format(return_code))
			# if (return_code == 0) :
				# print("Success after {} tries".format(x))
				# break
				
			# else :
				# time.sleep(10 + random.randint(1,10))
				# print("Trying again...{}".format(x))
			
	# time.sleep(3)

# cmd = 'wget -c "http://dcpc-nwp.meteo.fr/services/PS_GetCache_DCPCPreviNum?token=__5yLVTdr-sGeHoPitnFc7TZ6MhBcJxuSsoZp6y0leVHU__&model=ARPEGE&grid=0.5&package=SP1&time=00H24H&referencetime=2018-05-05T00:00:00Z&format=grib2" -O arp_SP1_105H114H_00.grb2'
# return_code = subprocess.call(cmd, shell=True)
# sys.exit(0)
	
## find the bad downloads and request only them again
griblist = glob.glob('*.grb2')
for grib in griblist:
	size = os.path.getsize(grib)
	if (size < 500):
		redoPackage = grib[4:7]
		redoFcst = grib[8:16]
		print("{} - {}".format(grib, size))
		print("{} -- {}".format(redoPackage, redoFcst))
		## download loop
		print ("Redoing download for {} -----------------".format(grib))
		outfile = "arp_{}_{}_{}.grb2".format(redoPackage, redoFcst, refhour)
		url = '"http://dcpc-nwp.meteo.fr/services/PS_GetCache_DCPCPreviNum?token={}&model=ARPEGE&format=grib2&grid=0.5&grid2=0.5&package={}&time={}&referencetime={}T{}%3A00%3A00Z"'.format(mfToken, redoPackage, redoFcst, refdate, refhour)
		cmd = 'wget -c {} -O {}'.format(url, outfile)
		print(cmd)
		for x in range(1, 21) :
			# return_code = subprocess.call('wget -q -c --show-progress {} -O {}'.format(url, outfile ), shell=True)
			return_code = subprocess.call(cmd, shell=True)
			print("WGET return code is {}".format(return_code))
			if (return_code == 0) :
				print("Success after {} tries".format(x))
				break
				
			else :
				time.sleep(10 + random.randint(1,10))
				print("Trying again...{}".format(x))


	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at %s") % datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')
print("Job took %f minutes") % ((tend - tstart) / 60)
	
