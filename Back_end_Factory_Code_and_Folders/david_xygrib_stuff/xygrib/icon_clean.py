#!/usr/bin/python

import sys
import os
import glob



## just in case, delete any remaining files
griblist = glob.glob('*.*2')
for grib in griblist:
	os.remove(grib)

