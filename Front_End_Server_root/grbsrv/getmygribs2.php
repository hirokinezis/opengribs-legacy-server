<?php
// ================================================================
// Server side script to handle XyGrib requests from grib server

// this is VERSION 20250605
// ================================================================
// log the request
// $logline = date("Ymd_His").":".get_ip().":".$_SERVER['QUERY_STRING'];
// error_log( $logline."\n", 3, "request.log");

// system("rm -f /var/www/grbsrv/debug/debug.log", $output);
// error_log( "At point 1\n", 3, "/var/www/grbsrv/debug/debug.log");

//
// General error message disactivating the grib preparing process
//
print json_response("5 September 2026 -The server preparing and serving the GRIB datasets is currently not available to us. https://github.com/opengribs/XyGrib/issues/326", 503);
exit();



//
// Prevent concurrent requests from an IP which has an unfinished job and prevent requests when overloaded
//
$requestIP = get_ip();
$load = sys_getloadavg();
// $load_limit = 4.0;
$load_limit = 4.0;

// safety routine to create the ips folder if it vanishes 
if (!file_exists("ips")) {
	mkdir ("ips");

}

// check for concurrent request and overload
// 
if (!file_exists("ips/".$requestIP)) {
	//
	// first check for server load limit and reject if too busy
	//
	if ($load[0] >= $load_limit) {
		// log the overload rejection
		$logline = date("Ymd_His").":".$requestIP.":OVERLOAD_REJECTED_Load-".$load[0]."_".$_SERVER['QUERY_STRING'];
		error_log( $logline."\n", 3, "request.log");

		// print json_response("GRIB server is too busy at this moment. Please try again later. Data Harvesting and SCRIPTED downloads are the cause of the load. Offenders will be blacklisted.", 503);
		print json_response("GRIB server is too busy at this moment. Please try again later.", 503);
		exit();
	}

	// no concurrent request so make the semaphore
	mkdir ("ips/$requestIP");
	// log the request
	$logline = date("Ymd_His").":".$requestIP.":Load-".$load[0]."_".$_SERVER['QUERY_STRING'];
	error_log( $logline."\n", 3, "request.log");
	
}
else {
	// log the concurrent rejection
	$logline = date("Ymd_His").":".$requestIP.":CONCURRENT_REJECTED_Load-".$load[0]."_".$_SERVER['QUERY_STRING'];
	error_log( $logline."\n", 3, "request.log");

	print json_response("This IP has a previous job running. Please wait for that job to finish before retrying. (max. 10min).", 400);
	exit();
}

	

//
// continue to do the job
//
parse_str($_SERVER["QUERY_STRING"], $qry);

// error_log( "At point 2: Qry string :".$_SERVER["QUERY_STRING"]."\n", 3, "/var/www/grbsrv/debug/debug.log");

// validation 
if (!validate_query($qry)) {
	print json_response("Request was found to be unvalid", 400);
	my_exit();
}	

$shortNames = array('gfs_p25_'=>'gfs', 'gfs_p50_'=>'gfs', 'gfs_1p0_'=>'gfs', 'icon_p25_'=>'ico', 
					'arpege_p50_'=>'arp', 'ecmwf_p50_'=>'ecm', 'nam_conus_12km_'=>'nco', 
					'nam_pacific_12km_'=>'npa', 'nam_cacbn_12km_'=>'ncb', 
					'icon_eu_p06_'=>'ice', 'arpege_eu_p10_'=>'are', 'arome_p025_'=>'aro');
					
$model = $qry['model'];
$wmodel = $qry['wmdl'];
$cyc = $qry['cyc'];
// get shortname for model
$mod = $shortNames[$model];
$wmod = substr($wmodel,0,3);

// safety routine to create the downloads folder if it vanishes (happened before!)
if (!file_exists("downloads")) {
	mkdir ("downloads");
}
	


// create a unique folder as the job uid
// creation of the folder serves as a semaphore on the uid
$localFolderName = make_download_folder();
if (!file_exists( "downloads/$localFolderName")){
	print json_response("Server problem", 500);
	my_exit();
}

// determine if the request is for atm or atm and wave or wave only
$atmOnly = ($wmodel == "none" || strlen($qry['wpar']) < 2);
$waveOnly = (strlen($qry['wpar']) >= 2 && ($model == "none" || strlen($qry['par']) < 2));

// echo "model is $model <br>";
// echo "len par is ".strlen($qry['par'])."<br>";
// echo "atmonly is $atmOnly <br>";
// echo "wavonly is $waveOnly <br>";

// echo "first part is ".(strlen($qry['wpar']) >= 2)."<br>";
// echo "second part is ".($model == "none"). "<br>";
// echo  "third part is ".(strlen($qry['par']) < 2) . "<br>";



// determine the atm and wave run cycles
$cycle = "";

// get refDate, uRefDate and endDate in an array
$dateStuff = [];
if (!$waveOnly) {

	$cycle = get_cycle($cyc, $mod);
	get_date_stuff($model, $cycle, $qry, $dateStuff);

}

// $wDateStuff = [];
// get_date_stuff($wmodel, $cycle, $qry, $wDateStuff);
// $tmp = $wDateStuff['uRefDate'];
// echo "wav uref is $tmp <br>";

$fileExists = false;
$filename = "";

if ($atmOnly) 
{ 	
	// error_log( "At point 3: atmOnly is true \n", 3, "/var/www/grbsrv/debug/debug.log");
	// we prepare only an atm grib
	// fileName will only include atm model
	$MODEL = strtoupper($model);
	$fileName = date("Ymd_His")."_$MODEL$cycle.grb2";
	
	// error_log( "Before do_atm_job (atm only): localFolderName is $localFolderName fileName is $fileName cycle is $cycle \n", 3, "/var/www/grbsrv/debug/debug.log");

	// do_atm_job($model, $cycle, $qry, $dateStuff, $localFolderName, $fileName);
	do_atm_job($model, $cycle, $qry, $dateStuff, $localFolderName, "atm.grb2");

	// system("wgrib2 downloads/$localFolderName/atm.grb2 -set_grib_type c3 -grib_out downloads/$localFolderName/$fileName > /dev/null", $output);
	system("mv downloads/$localFolderName/atm.grb2 downloads/$localFolderName/$fileName", $output);
		

	
} 
else if ($waveOnly)
{
	// fileName will only include wave model
	// error_log( "At point 4: waveOnly is true \n", 3, "/var/www/grbsrv/debug/debug.log");

	$cycle = get_cycle($cyc, $wmod);
	$wcycle = $cycle;
	$MODEL = strtoupper($wmodel);
	$fileName = date("Ymd_His")."_$MODEL$cycle.grb2";
	get_date_stuff($wmodel, $cycle, $qry, $dateStuff);

	// do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $localFolderName, $fileName);
	do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $localFolderName, "wave.grb2");
	// system("wgrib2 downloads/$localFolderName/wave.grb2 -set_grib_type jpeg -grib_out downloads/$localFolderName/$fileName > /dev/null", $output);
	system("mv downloads/$localFolderName/wave.grb2 downloads/$localFolderName/$fileName", $output);
	
}
else 
{ // we need to run both atm and wave jobs and then combine them for download file
	
	$MODEL = strtoupper($model).strtoupper($wmodel);
	$fileName = date("Ymd_His")."_$MODEL$cycle.grb2";
	// decide which cycle to match the atm grib and set the start time accordingly
	$wcycle = $cycle; //default
	if ($mod == "gfs" && ($wmod == "gwa" || $wmod == "ewa")) {
		if ($cycle == "06" ) {
			$wcycle = "00";
			$dateStuff['wStartAdjust'] = 6;
		}
		if ($cycle == "18" ) {
			$wcycle = "12";
			$dateStuff['wStartAdjust'] = 6;
		}
	}
	// get_date_stuff($wmodel, $wcycle, $qry, $wDateStuff);
	// error_log( "Before do_atm_job (both atm and wave): localFolderName is $localFolderName \n", 3, "/var/www/grbsrv/debug/debug.log");

	do_atm_job($model, $cycle, $qry, $dateStuff, $localFolderName, "atm.grb2");
	// system("wgrib2 downloads/$localFolderName/atm.grb2 -set_grib_type c3 -grib_out downloads/$localFolderName/atmc3.grb2> /dev/null", $output);
	system("mv downloads/$localFolderName/atm.grb2 downloads/$localFolderName/atmc3.grb2", $output);
	
	do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $localFolderName, "wave.grb2");
	// system("wgrib2 downloads/$localFolderName/wave.grb2 -set_grib_type same -grib_out downloads/$localFolderName/wavejp.grb2> /dev/null", $output);
	system("mv downloads/$localFolderName/wave.grb2 downloads/$localFolderName/wavejp.grb2", $output);
	
	system( "cat downloads/$localFolderName/atmc3.grb2 downloads/$localFolderName/wavejp.grb2 > downloads/$localFolderName/$fileName" , $output);
	// system( "gzip downloads/$localFolderName/$fileName", $output);	
}
// with good return value...
// get size of file & checksum
$fileExists = file_exists( "downloads/$localFolderName/$fileName");
$filesha1 = "";
$filesize = 0;

if ($fileExists) {
	$fileSize = filesize("downloads/$localFolderName/$fileName");
	$filesha1 = sha1_file("downloads/$localFolderName/$fileName");
	if ($fileSize < 500){
		print json_response("Request failed", 422);
		my_exit();
	}	
	if ($fileSize > 64000000) {
		print json_response("File is too big. Max is 64MB", 422);
		system( "rm -Rf downloads/$foldername/");
		my_exit();
	}			
} else {
	
	print json_response("Request failed", 422);
	my_exit();
}

system ( "./purge.sh > /dev/nul 2>&1", $output);

$rsp = [];
$rsp['url'] = "http://grbsrv.opengribs.org/downloads/$localFolderName/$fileName";
$rsp['size'] = $fileSize;
$rsp['sha1'] = $filesha1;

// error_log( "At end point: fileSize is $fileSize \n", 3, "/var/www/grbsrv/debug/debug.log");
// error_log( "At end point: rsp['url'] is ".$rsp['url']." \n", 3, "/var/www/grbsrv/debug/debug.log");

print json_response($rsp, 200);

// echo "<br>link is <a href='http://grbsrv.opengribs.org/downloads/$localFolderName/$fileName.gz'>download</a>";
my_exit();

/////////////////////////////////////
//// helper functions
///////////////////////////////////
function json_response($message = null, $code = 200)
{
    header('Content-Type: application/json');
     return json_encode(array(
        'status' => $code < 300, // success or not?
        'message' => $message
        ));
}

function do_atm_job ($model, $cycle, $qry, $dateStuff, $localFolderName, $fileName) {

	$days = $qry['days'];
	$interval  = $qry['intv'];
	$paramStr = $qry['par'];

	$mod = substr($model,0,3);

	if ($mod == "ico") {
		$gph = "DIST";
	} else {
		$gph = "HGT";
	}

	$params = explode(';', substr($paramStr,0,-1));
	$fstr = "";

	foreach ($params as $p) {
		switch ($p) {
			case 'W':
				$fstr .= ":UGRD:10 m|:VGRD:10 m|";
				break;
			case 'P':
				$fstr .= ":PRMSL:|";
				break;
			case 'p':
				$fstr .= ":PRES:mean sea level:|";
				break;
			case 'R':
				if ($model == "icon_eu_p06_" || $model == "arpege_eu_p10_" || $model == "arome_p025_") {
					$fstr .= ":TPRATE:|";
				} else {
					$fstr .= ":APCP:|";
				}
				break;
			case 'r':
				$fstr .= ":REFC:|";
				break;
			case 'C':
				$fstr .= ":TCDC:|";
				break;
			case 'T':
				$fstr .= ":TMP:2 m|";
				break;
			case 'H':
				$fstr .= ":RH:2 m|";
				break;
			case 'I':
				$fstr .= ":$gph:0C isotherm|";
				break;
			case 'm':
				$fstr .= ":TMIN:2 m|";
				break;
			case 'M':
				$fstr .= "TMAX:2 m|";
				break;
			case 'S':
				$fstr .= ":SNOD:surface:|";
				break;
			case 's':
				$fstr .= ":CSNOW:surface:|";
				break;
			case 'Z':
				$fstr .= ":CFRZR:surface:|";
				break;
			case 'c':
				$fstr .= ":CAPE:|";
				break;
			case 'i':
				$fstr .= ":CIN:surface:|";
				break;
			case 'G':
				$fstr .= ":GUST:|";
				break;
			case '2':
				$fstr .= ":HGT:200 mb:|:RH:200 mb:|:TMP:200 mb:|:UGRD:200 mb:|:VGRD:200 mb:|";
				break;
			case '3':
				$fstr .= ":HGT:300 mb:|:RH:300 mb:|:TMP:300 mb:|:UGRD:300 mb:|:VGRD:300 mb:|";
				break;
			case '4':
				$fstr .= ":HGT:400 mb:|:RH:400 mb:|:TMP:400 mb:|:UGRD:400 mb:|:VGRD:400 mb:|";
				break;
			case '5':
				$fstr .= ":HGT:500 mb:|:RH:500 mb:|:TMP:500 mb:|:UGRD:500 mb:|:VGRD:500 mb:|";
				break;
			case '6':
				$fstr .= ":HGT:600 mb:|:RH:600 mb:|:TMP:600 mb:|:UGRD:600 mb:|:VGRD:600 mb:|";
				break;
			case '7':
				$fstr .= ":HGT:700 mb:|:RH:700 mb:|:TMP:700 mb:|:UGRD:700 mb:|:VGRD:700 mb:|";
				break;
			case '8':
				$fstr .= ":HGT:850 mb:|:RH:850 mb:|:TMP:850 mb:|:UGRD:850 mb:|:VGRD:850 mb:|";
				break;
			case '9':
				// ICON has 950mb and not 925mb
				$fstr .= ($mod == "ico" ? ":HGT:950 mb:|:RH:950 mb:|:TMP:950 mb:|:UGRD:950 mb:|:VGRD:950 mb:|" 
				                         : ":HGT:925 mb:|:RH:925 mb:|:TMP:925 mb:|:UGRD:925 mb:|:VGRD:925 mb:|");
				break;
			case 'skewt':
				$fstr .= ":PRES:surface:|:HGT:500 mb:|" .
				":UGRD:100 mb:|:VGRD:100 mb:|:RH:100 mb:|:TMP:100 mb:|".
				":UGRD:200 mb:|:VGRD:200 mb:|:RH:200 mb:|:TMP:200 mb:|".
				":UGRD:300 mb:|:VGRD:300 mb:|:RH:300 mb:|:TMP:300 mb:|".
				":UGRD:400 mb:|:VGRD:400 mb:|:RH:400 mb:|:TMP:400 mb:|".
				":UGRD:500 mb:|:VGRD:500 mb:|:RH:500 mb:|:TMP:500 mb:|".
				":UGRD:550 mb:|:VGRD:550 mb:|:RH:550 mb:|:TMP:550 mb:|".
				":UGRD:600 mb:|:VGRD:600 mb:|:RH:600 mb:|:TMP:600 mb:|".
				":UGRD:650 mb:|:VGRD:650 mb:|:RH:650 mb:|:TMP:650 mb:|".
				":UGRD:700 mb:|:VGRD:700 mb:|:RH:700 mb:|:TMP:700 mb:|".
				":UGRD:750 mb:|:VGRD:750 mb:|:RH:750 mb:|:TMP:750 mb:|".
				":UGRD:800 mb:|:VGRD:800 mb:|:RH:800 mb:|:TMP:800 mb:|".
				":UGRD:850 mb:|:VGRD:850 mb:|:RH:850 mb:|:TMP:850 mb:|".
				":UGRD:900 mb:|:VGRD:900 mb:|:RH:900 mb:|:TMP:900 mb:|".
				":UGRD:925 mb:|:VGRD:925 mb:|:RH:925 mb:|:TMP:925 mb:|".
				":UGRD:950 mb:|:VGRD:950 mb:|:RH:950 mb:|:TMP:950 mb:|".
				":UGRD:975 mb:|:VGRD:975 mb:|:RH:975 mb:|:TMP:975 mb:|".
				":UGRD:1000 mb:|:VGRD:1000 mb:|:RH:1000 mb:|:TMP:1000 mb:|";
				break;
			// default:
				// print json_response("Bad parameter", 400);
				// my_exit();
		}
	}
	// pop the last OR character from the filter string
	$fstr = substr($fstr, 0, -1);

	$filterStr = "'".$fstr."'";
	$rectangle = get_rectangle($qry);
	// echo "rectangle is $rectangle <br>";
	// echo "<br/>Filter string is $filterStr <br/>";
	$remoteFileName = $localFolderName; // with no extension
	$remoteFilePath = "/home/david/xygrib/remote/jobs/$remoteFileName".".grb2";
	$endDate = $dateStuff['endDate'];
	$modCycle = "$model$cycle";
	
	// echo "Atm cycle is $cycle <br>";
	// $strttemp = $dateStuff['uRefDate'];
	// echo "Atm startFcst is $strttemp <br>";

	// give job to worker for atmosphere file
	// system("./getatm.sh $modCycle $interval $endDate $lon $lat $filterStr $remoteFilePath $cycle", $output);
	
	
	system("./getatm22.sh $modCycle $interval $endDate $rectangle $filterStr $remoteFilePath $cycle $remoteFileName", $output);

	// echo "$output <br/>";


}

function do_wave_job ($wmodel, $wcycle, $cycle, $qry, $dateStuff, $localFolderName, $fileName) {

	$days = $qry['days'];
	$interval  = $qry['intv'];
	$wParamStr = $qry['wpar'];

	$params = explode(';', substr($wParamStr,0,-1));
	$fstr = "";

	foreach ($params as $p) {
		switch ($p) {
			case 's':
				$fstr .= ":HTSGW:|";
				break;
			case 'h':
				$fstr .= ":WVHGT:|";
				break;
			case 'd':
				$fstr .= ":WVDIR:|";
				break;
			case 'p':
				$fstr .= ":WVPER:|";
				break;
			case 'H':
				$fstr .= ":SWELL:|";
				break;
			case 'D':
				$fstr .= ":SWDIR:|";
				break;
			case 'P':
				$fstr .= ":SWPER:|";
				break;
			// default:
				// print json_response("Bad request", 400);
				// my_exit();
				
		}
	}

	// pop the last OR character from the filter string
	$fstr = substr($fstr, 0, -1);

	$filterStr = "'".$fstr."'";
	$rectangle = get_rectangle($qry);
	// echo "rectangle is $rectangle <br>";

	// echo "<br/>Filter string is $filterStr <br/>";
	
	// start is ref or adjusted when cycles don't match
	$startFcst = $dateStuff['uRefDate']; // + $dateStuff["wStartAdjust"] * 3600;

	$remoteFileName = $localFolderName; // with no extension
	$remoteFilePath = "/home/david/xygrib/remote/jobs/$remoteFileName".".grb2";

	$wmodCycle = $wmodel.$wcycle;
	$endDate = $dateStuff['endDate'];
    // echo "wave startFcst is $startFcst <br>";
	// echo "wave cycle is $wcycle <br>";
	// error_log( "At point 6: startFcst is: ".$startFcst."\n", 3, "/var/www/grbsrv/debug/debug.log");
	// give job to worker for wave file
	system("./getwave22.sh $wmodCycle $interval $endDate $rectangle $filterStr $remoteFilePath $startFcst $cycle $remoteFileName", $output);

	// echo "$output <br/>";


}
// extract rectangle coordinates from query and format for wgrib2
function get_rectangle($qry) {
	$y = $qry['la1'];
	$Y = $qry['la2'];
	if ( (float)$qry['lo2'] < 0 ) {
		$x = ((float)$qry['lo1'] > 0 ? (float)$qry['lo1'] : (float)$qry['lo1'] + 360);
		$X = (float)$qry['lo2'] + 360;
	} else {
		$x = $qry['lo1'];
		$X = $qry['lo2'];
		
	}
	return "'$x:$X $y:$Y'";
}
// create unique download folder for job
function make_download_folder() {	
	$x = 0;
	do {
		$name = (string) milliseconds();
		system("mkdir downloads/$name", $failed); // fails if already exists
		$x++;
		
	} while ($failed && $x < 100);
	// echo "failed is $failed <br/>";
	// echo "folder is $name<br/>";
	// echo "x is $x <br/>";	
	return $name;	
}

// used to create unique download folders
function milliseconds() {
    $mt = explode(' ', microtime());
    return ((int)$mt[1]) * 1000 + ((int)round($mt[0] * 1000));
}

// gets the cycle requested
function get_cycle($cyc, $mod){
	switch ($cyc) {
		case '00':
			$c = $cyc;
			break;
		case '06':
			$c = $cyc;
			break;
		case '12':
			$c = $cyc;
			break;
		case '18':
			$c = $cyc;
			break;
		case 'last':
			$c = get_last_cycle($mod );
			break;
	}
	return $c;
}

// gets the latest cycle from the model status file
function get_last_cycle($mod) {
	$f = fopen("status/".$mod."_status.txt", 'r');
	$value = rtrim(fgets($f));
	fclose($f);
	return $value;
}

// calculate timing stuff
function get_date_stuff($model, $cycle, $qry, &$ds) {
	$days = $qry['days'];
	// get the reference date and time from the index file
	$f = fopen("data/$model$cycle.inv", 'r');
	$line = fgets($f);
	fclose($f);
	$ds['refDate'] = substr($line,strpos($line, "d=") + 2 ,10);
	$ds['uRefDate'] = date_timestamp_get(date_create_from_format("YmdH", $ds['refDate']));
	$ds['endDate'] = (string) ($ds['uRefDate'] + ($days * 86400)) ;
	$ds['wStartAdjust'] = 0; //default
	
}

function get_diff($atmCycle, $waveCycle) {
	$d = (int)$atmCycle - (int)$waveCycle;
	if ( $d >= 0)
		return $d;
	else
		return $d +24;	
	
}
function validate_query($q){
	$arr = array('none', 'gfs_p25_', 'gfs_p50_', 'gfs_1p0_', 'icon_p25_', 'arpege_p50_', 'ecmwf_p50_', 'nam_conus_12km_', 'nam_pacific_12km_', 'nam_cacbn_12km_', 'icon_eu_p06_', 'arpege_eu_p10_', 'arome_p025_');
	$warr = array('none', 'ww3_p50_', 'gwam_p25_', 'ewam_p05_');
	$w2 = array('gwam_p25_', 'ewam_p05_');
	$m = $q['model'];
	$wm = $q['wmdl'];
	$m3 = array('gfs_p25_', 'gfs_p50_', 'gfs_1p0_', 'nam_conus_12km_', 'nam_pacific_12km_', 'nam_cacbn_12km_', 'icon_eu_p06_', 'arpege_eu_p10_', 'arome_p025_');
	$m2 = array('icon_p25_', 'arpege_p50_', 'ecmwf_p50_');
	$la1 = (float)$q['la1'];
	$la2 = (float)$q['la2'];
	$lo1 = (float)$q['lo1'];
	$lo2 = (float)$q['lo2'];
	$intv = (int)$q['intv'];
	$cy = $q['cyc'];
	$c2 = array('00', '12', 'last');
	$c4 = array('00', '06', '12','18', 'last');
	
	// check for regional models at least partially in bounds
	$xMin = ($lo1 > 180.0) ? $lo1 - 360.0 : $lo1;
	$xMax = ($lo2 > 180.0) ? $lo2 - 360.0 : $lo2;
	
	if ( $wm == "ewam_p05_" && ($la1 > 66 || $la2 < 30 || $xMin > 42 || $xMax < -10.5) ) {
		print json_response("EWAM request out of bounds", 400);
		my_exit();
	}
	if ( $m == "nam_conus_12km_" && ($la1 > 61.31 || $la2 < 12.22 || $xMin > -49.416 || $xMax < -152.879) ) {
		print json_response("NAM_CONUS request out of bounds", 400);
		my_exit();
	}
	if ( $m == "nam_pacific_12km_" && ($la1 > 32.973 || $la2 < 8.133 || $xMin > -140.084 || $xMax < -170.0) ) {
		print json_response("NAM_PACIFIC request out of bounds", 400);
		my_exit();
	}
	if ( $m == "nam_cacbn_12km_" && ($la1 > 30.054 || $la2 < 0.138 || $xMin > -60.148 || $xMax < -100.0) ) {
		print json_response("NAM_CACBN request out of bounds", 400);
		my_exit();
	}
	if ( $m == "icon_eu_p06_" && ($la1 > 70.5 || $la2 < 29.5 || $xMin > 45.0 || $xMax < -23.5) ) {
		print json_response("ICON_EU request out of bounds", 400);
		my_exit();
	}
	if ( $m == "arpege_eu_p10_" && ($la1 > 72 || $la2 < 20 || $xMin > 42 || $xMax < -32) ) {
		print json_response("ARPEGE_EU request out of bounds", 400);
		my_exit();
	}
	if ( $m == "arome_p025_" && ($la1 > 53 || $la2 < 38 || $xMin > 12 || $xMax < -8) ) {
		print json_response("AROME 0.025 request out of bounds", 400);
		my_exit();
	}
	
	if ($m == "none" && $wm == "none")
		return false;
	if (!(in_array($m, $arr)))
		return false;
	if (!($la1 <= 90 && $la1 >= -90 && $la1 < $la2))
		return false;
	
	
	if (!($la2 <= 90 && $la2 >= -90))	
		return false;
	// if (!($lo1 <= 180 && $lo1 >= -180))
		// return false;
	// if (!($lo2 <= 180 && $lo2 >= -180))
		// return false;
	if (!(in_array($intv, array(1,3,6,12,24))))
		return false;
	if ($m != "none")
		if (!((in_array($m, $m3) && in_array($cy, $c4)) || (in_array($m, $m2) && in_array($cy, $c2))))
			return false;

	if (!(in_array($wm, $warr)))
		return false;

	if ($m == "none") { // check wave settings
		if (!(in_array($wm, $w2) && in_array($cy, $c2) || $wm == "ww3_p50_"))
			return false;
	}
	if ((strlen($q['par']) < 2 && strlen($q['wpar']) < 2 ))
		return false;

	return true;
}
	
	function get_ip() {
  //Just get the headers if we can or else use the SERVER global.
  if ( function_exists( 'apache_request_headers' ) ) {
    $headers = apache_request_headers();
  } else {
    $headers = $_SERVER;
  }
  //Get the forwarded IP if it exists.
  if ( array_key_exists( 'X-Forwarded-For', $headers ) && filter_var( $headers['X-Forwarded-For'], FILTER_VALIDATE_IP, FILTER_FLAG_IPV4 ) ) {
    $the_ip = $headers['X-Forwarded-For'];
  } elseif ( array_key_exists( 'HTTP_X_FORWARDED_FOR', $headers ) && filter_var( $headers['HTTP_X_FORWARDED_FOR'], FILTER_VALIDATE_IP, FILTER_FLAG_IPV4 ) ) {
    $the_ip = $headers['HTTP_X_FORWARDED_FOR'];
  } else {
      
    $the_ip = filter_var( $_SERVER['REMOTE_ADDR'], FILTER_VALIDATE_IP, FILTER_FLAG_IPV4 );
  }
  return $the_ip;
}

	function my_exit() {
		rmdir ("ips/".get_ip());
		exit();
	}

?>