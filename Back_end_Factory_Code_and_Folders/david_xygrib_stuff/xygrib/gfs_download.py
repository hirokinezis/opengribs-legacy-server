#!/usr/bin/python

## NOMADS GRIB FILTER VERSION

import subprocess
import sys
import os
import glob
import time
import datetime

debug = False

tstart = time.time()
print("*******************************************************")
print("Started at {}".format( datetime.datetime.fromtimestamp(tstart).strftime('%Y-%m-%d %H:%M:%S') ))
etaTime = (datetime.datetime.fromtimestamp(tstart) + datetime.timedelta(minutes=90)).strftime('%H:%M')


## update status file unless in debug mode
if (debug == False):
	print("updating status file")
	return_code = subprocess.call("sudo ./set_gfs_status_wip.sh %s " % etaTime, shell=True)
	print("Return code for updating status file is {}".format(return_code))
	return_code = subprocess.call("rsync -q -e ssh /home/david/xygrib/status/gfs_status.txt ubuntu@opengribs:/var/www/grbsrv/status/", shell=True)
	print("Return code for transferring status file is {}".format(return_code))

# print sys.argv
# print len(sys.argv)
os.chdir("/home/david/xygrib/gfs25/raw")
print ("current directory is %s" % os.getcwd() )

## just incase, delete any remaining files
griblist = glob.glob('gfs.0p25*.grb2')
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
if ( int(currentHour) >= (int(refhour) + 4) % 24 ) :
	refdate = datetime.datetime.fromtimestamp(tstart).strftime('%Y%m%d')
else :
	refdate = (datetime.datetime.fromtimestamp(tstart) - datetime.timedelta(days=1)).strftime('%Y%m%d')

print("Refdate is %s" % refdate)

if (len(sys.argv) == 3) :
	debug = True
	
print ("Refhour is {}".format(refhour))
print ("Debug is {}".format(debug))

# url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl\
# ?file=gfs.t{}z.pgrb2.0p25.f{:03d}\
# &lev_0C_isotherm=on&lev_1000_mb=on\
# &lev_100_mb=on&lev_10_m_above_ground=on&lev_200_mb=on&lev_2_m_above_ground=on\
# &lev_300_mb=on&lev_400_mb=on&lev_500_mb=on&lev_550_mb=on&lev_600_mb=on\
# &lev_650_mb=on&lev_700_mb=on&lev_750_mb=on&lev_800_mb=on&lev_850_mb=on\
# &lev_900_mb=on&lev_925_mb=on&lev_950_mb=on&lev_975_mb=on&lev_entire_atmosphere=on\
# &lev_mean_sea_level=on&lev_surface=on&var_APCP=on&var_CAPE=on&var_CFRZR=on\
# &var_CIN=on&var_CSNOW=on&var_GUST=on&var_HGT=on&var_PRES=on\
# &var_PRMSL=on&var_RH=on&var_SNOD=on&var_TCDC=on&var_TMAX=on&var_TMIN=on\
# &var_TMP=on&var_UGRD=on&var_VGRD=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90\
# &dir=%2Fgfs.{}{}"
# https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25_1hr.pl
# url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl\
url = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25_1hr.pl\
?file=gfs.t{}z.pgrb2.0p25.f{:03d}\
&lev_0C_isotherm=on&lev_1000_mb=on\
&lev_100_mb=on&lev_10_m_above_ground=on&lev_200_mb=on&lev_2_m_above_ground=on\
&lev_300_mb=on&lev_400_mb=on&lev_500_mb=on&lev_550_mb=on&lev_600_mb=on\
&lev_650_mb=on&lev_700_mb=on&lev_750_mb=on&lev_800_mb=on&lev_850_mb=on\
&lev_900_mb=on&lev_925_mb=on&lev_950_mb=on&lev_975_mb=on&lev_entire_atmosphere=on\
&lev_entire_atmosphere_%5C%28considered_as_a_single_layer%5C%29=on\
&lev_mean_sea_level=on&lev_surface=on&var_APCP=on&var_CAPE=on&var_CFRZR=on\
&var_CIN=on&var_CSNOW=on&var_GUST=on&var_HGT=on&var_PRES=on\
&var_PRMSL=on&var_REFC=on&var_RH=on&var_SNOD=on&var_TCDC=on&var_TMAX=on&var_TMIN=on\
&var_TMP=on&var_UGRD=on&var_VGRD=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90\
&dir=%2Fgfs.{}%2F{}%2Fatmos"

# https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?file=gfs.t12z.pgrb2.0p25.f003&lev_mean_sea_level=on&var_PRMSL=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90
# &dir=%2Fgfs.20190612%2F12


# https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?file=gfs.t12z.pgrb2.0p25.anl&lev_mean_sea_level=on&var_PRMSL=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90&dir=%2Fgfs.20190612%2F12

# https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?file=gfs.t00z.pgrb2.0p25.anl&lev_mean_sea_level=on&var_PRMSL=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90&dir=%2Fgfs.2019061200

# http://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?file=gfs.t00z.pgrb2.0p25.f006&lev_10_m_above_ground=on&var_UGRD=on&var_VGRD=on&leftlon=0&rightlon=360&toplat=90&bottomlat=-90&dir=%2Fgfs.2018031700			
## download f000, f003, f006 ... f240
for i in range(0,241,3):
	print ("Downloading grib for f{:03d}".format(i))
	return_code = subprocess.call('wget -q -O gfs.0p25.{}.t{}z.f{:03d}.grb2 "{}" > /dev/null '.format(refdate, refhour, i, url.format(refhour, i, refdate, refhour)), shell=True)
	print("Return code for wget is {}".format(return_code))
	time.sleep(0.5)

	

	
print("\nProcessing complete\n")
tend = time.time()
print("Ended at {}".format(datetime.datetime.fromtimestamp(tend).strftime('%Y-%m-%d %H:%M:%S')))
print("Job took {} minutes".format((tend - tstart) / 60))
print("*******************************************************")
	
