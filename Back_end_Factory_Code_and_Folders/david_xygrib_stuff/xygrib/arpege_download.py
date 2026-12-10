#!/usr/bin/python

import subprocess
import sys
import os
import glob
import time
import datetime
import random

tstart = time.time()
print("*******************************************************")
print("Started at {}".format(datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S')))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=43)).strftime('%H:%M')

## arrays of vars to drive the download
package = []
package.append({"name":"SP1"})
package.append({"name":"SP2"})
package.append({"name":"IP1"})

fcstTimes = []
fcstTimes.append({"name":"000H024H"})
fcstTimes.append({"name":"025H048H"})
fcstTimes.append({"name":"049H072H"})
fcstTimes.append({"name":"073H102H"})
# DAVID change needs to be checked for 105H
# fcstTimes.append({"name":"105H114H"})


## update status file
print("updating status file")
return_code = subprocess.call("sudo ./set_arpege_status_wip.sh %s " % etaTime, shell=True)
print("Return code for updating status file is {}".format(return_code))
return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/arp_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
print("Return code for transferring status file is {}".format(return_code))

debug = False
# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/arpege/raw")
print ("current directory is {}".format(os.getcwd()))

## just in case, delete any remaining files
griblist = glob.glob('*.*')
for grib in griblist:
	os.remove(grib)

if (len(sys.argv) < 2):
	print ("Refhour parameter missing")
	sys.exit(1)
	
refhour = sys.argv[1]
currentHour = datetime.datetime.fromtimestamp(tstart).strftime('%H')

## cycle publish at about 4 hrs later 
## thus if current hour UTC is less than (refhour + 4) mod 24 , 
## then we probably need to set the refdate back by one day
if ( int(currentHour) >= (int(refhour) + 3) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y-%m-%d')

print("Refdate is {}".format(refdate))	
print ("Refhour is {}".format(refhour))
mfToken = os.environ.get("METEOFRANCE_API_TOKEN", "")

for p in package:
	pname = p["name"]
	print ("Downloading package {} ======================================".format(pname))

	for f in fcstTimes:
		fcst = f["name"]
		# download package files
		print ("Downloading gribs for fcstTimes {} ------".format(fcst))
		outfile = "arp_{}_{}_{}.grb2".format(pname, fcst, refhour)
		# url = '"http://dcpc-nwp.meteo.fr/services/PS_GetCache_DCPCPreviNum?token={}&model=ARPEGE&format=grib2&grid=0.5&grid2=0.5&package={}&time={}&referencetime={}T{}%3A00%3A00Z"'.format(mfToken, pname, fcst, refdate, refhour)
		# https://object.data.gouv.fr/meteofrance-pnt/pnt/2025-04-01T06:00:00Z/arpege/025/SP1/arpege__025__SP1__000H024H__2025-04-01T06:00:00Z.grib2\
		# https://object.data.gouv.fr/meteofrance-pnt/pnt/2026-05-16T00:00:00Z/arpege/025/SP1/arpege__025__SP1__000H24H__2026-05-16T00:00:00Z.grib2"
		# url = '"https://object.data.gouv.fr/meteofrance-pnt/pnt/{}T{}:00:00Z/arpege/025/{}/arpege__025__{}__{}__{}T{}:00:00Z.grib2"'.format(refdate, refhour, pname, pname, fcst, refdate, refhour)
		url = '"https://meteofrance-pnt.s3.rbx.io.cloud.ovh.net/pnt/{}T{}:00:00Z/arpege/025/{}/arpege__025__{}__{}__{}T{}:00:00Z.grib2"'.format(refdate, refhour, pname, pname, fcst, refdate, refhour)
		# https://meteofrance-pnt.s3.rbx.io.cloud.ovh.net/pnt/2026-05-16T12:00:00Z/arpege/025/SP1/arpege__025__SP1__000H024H__2026-05-16T12:00:00Z.grib2
        # print (url)
		# exit()

		cmd = 'wget -q -c -t 5 {} -O {}'.format(url, outfile)
		
		
		for x in range(1, 21) :
			return_code = subprocess.call(cmd, shell=True)
			print("WGET return code is {}".format(return_code))
			if (return_code == 0) :
				print("Success after {} tries".format(x))
				time.sleep(1)
				break
				
			else :
				time.sleep(random.randint(1,5))
				print("Trying again...{}".format(x))
			
	time.sleep(1)
	
## find the bad downloads and request only them again
print("DOING A RETRY FOR ZERO LENGTH DOWNLOADS ==========================================")
time.sleep(10)
griblist = glob.glob('*.grb2')
for grib in griblist:
	size = os.path.getsize(grib)
	if (size < 1000000):
		redoPackage = grib[4:7]
		redoFcst = grib[8:16]
		print("{} - {}".format(grib, size))
		print("{} -- {}".format(redoPackage, redoFcst))
		## download loop
		print ("Redoing download for {} -----------------".format(grib))
		outfile = "arp_{}_{}_{}.grb2".format(redoPackage, redoFcst, refhour)
		# url = '"http://dcpc-nwp.meteo.fr/services/PS_GetCache_DCPCPreviNum?token={}&model=ARPEGE&format=grib2&grid=0.5&grid2=0.5&package={}&time={}&referencetime={}T{}%3A00%3A00Z"'.format(mfToken, redoPackage, redoFcst, refdate, refhour)
		url = '"https://meteofrance-pnt.s3.rbx.io.cloud.ovh.net/pnt/{}T{}:00:00Z/arpege/025/{}/arpege__025__{}__{}__{}T{}:00:00Z.grib2"'.format(refdate, refhour, redoPackage, redoPackage, redoFcst, refdate, refhour)
		cmd = 'wget -q -c -t 5 {} -O {}'.format(url, outfile)
		# print(cmd)
		for x in range(1, 21) :
			# return_code = subprocess.call('wget -q -c --show-progress {} -O {}'.format(url, outfile ), shell=True)
			return_code = subprocess.call(cmd, shell=True)
			print("WGET return code is {}".format(return_code))
			if (return_code == 0) :
				print("Success after {} tries".format(x))
				break
				
			else :
				time.sleep(random.randint(1,5))
				print("Trying again...{}".format(x))


	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format( ((tend - tstart) / 60)))
print("*******************************************************")
	
