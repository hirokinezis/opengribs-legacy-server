<?php
//
// Server side script to handle Saildocs requests 
//
$logline = date("Ymd_His").":".get_ip().":".$_SERVER['QUERY_STRING'];
error_log( $logline."\n", 3, "saildocs.log");

parse_str($_SERVER["QUERY_STRING"], $qry);

// validation 
if (!validate_query($qry)) {
	print text_response("Bad request", 400);
	exit();
}	

$shortNames = array('gfs_p25_'=>'gfs', 'gfs_p50_'=>'gfs', 'gfs_1p0_'=>'gfs', 'icon_p25_'=>'ico', 
					'arpege_p50_'=>'arp', 'ecmwf_p50_'=>'ecm', 'nam_conus_12km_'=>'nco', 
					'nam_pacific_12km_'=>'npa', 'nam_cacbn_12km_'=>'ncb', 
					'icon_eu_p06_'=>'ice', 'arpege_eu_p10_'=>'are');
					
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
$folderName = make_download_folder();
if (!file_exists( "downloads/$folderName")){
	print text_response("Server problem", 500);
	exit();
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
{ // we prepare only an atm grib
	// fileName will only include atm model
	$MODEL = strtoupper($model);
	$fileName = date("Ymd_His")."_$MODEL.grb";
	
	// do_atm_job($model, $cycle, $qry, $dateStuff, $folderName, $fileName);
	do_atm_job($model, $cycle, $qry, $dateStuff, $folderName, "atm.grb2");
	// system( "gzip downloads/$folderName/$fileName", $output);
	system("wgrib2 downloads/$folderName/atm.grb2 -set_grib_type c3 -grib_out downloads/$folderName/$fileName > /dev/null", $output);
		

	
} 
else if ($waveOnly)
{
	// fileName will only include wave model
	$MODEL = strtoupper($wmodel);
	$fileName = date("Ymd_His")."_$MODEL.grb";
	$cycle = get_cycle($cyc, $wmod);
	$wcycle = $cycle;
	get_date_stuff($wmodel, $cycle, $qry, $dateStuff);

	// do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $folderName, $fileName);
	do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $folderName, "wave.grb2");
	system("wgrib2 downloads/$folderName/wave.grb2 -set_grib_type jpeg -grib_out downloads/$folderName/$fileName > /dev/null", $output);
	// system("wgrib2 downloads/$folderName/wave.grb2 -set_grib_type same -grib_out downloads/$folderName/$fileName > /dev/null", $output);
	
}
else 
{ // we need to run both atm and wave jobs and then combine them for download file
	
	$MODEL = strtoupper($model).strtoupper($wmodel);
	$fileName = date("Ymd_His")."_$MODEL.grb";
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

	do_atm_job($model, $cycle, $qry, $dateStuff, $folderName, "atm.grb2");
	system("wgrib2 downloads/$folderName/atm.grb2 -set_grib_type c3 -grib_out downloads/$folderName/atmc3.grb2> /dev/null", $output);
	
	do_wave_job($wmodel, $wcycle, $cycle, $qry, $dateStuff, $folderName, "wave.grb2");
	// system("wgrib2 downloads/$folderName/wave.grb2 -set_grib_type jpeg -grib_out downloads/$folderName/wavejp.grb2> /dev/null", $output);
	system("wgrib2 downloads/$folderName/wave.grb2 -set_grib_type same -grib_out downloads/$folderName/wavejp.grb2> /dev/null", $output);
	
	system( "cat downloads/$folderName/atmc3.grb2 downloads/$folderName/wavejp.grb2 > downloads/$folderName/$fileName" , $output);
	// system( "gzip downloads/$folderName/$fileName", $output);	
}
// with good return value...
// get size of file & checksum
$fileExists = file_exists( "downloads/$folderName/$fileName");
$filesha1 = "";
$filesize = 0;

if ($fileExists) {
	$fileSize = filesize("downloads/$folderName/$fileName");
	$filesha1 = sha1_file("downloads/$folderName/$fileName");
	if ($fileSize < 500){
		print text_response("Request failed", 422);
		exit();
	}	
	if ($fileSize > 512000) {
		print text_response("File is too big. Max is 500KB", 422);
		system( "rm -Rf downloads/$foldername/");
		exit();
	}			
} else {
	print text_response("Request failed", 422);
	exit();
}

system ( "./purge.sh", $output);

$rsp = [];
$rsp['url'] = "http://grbsrv.opengribs.org/downloads/$folderName/$fileName";
$rsp['size'] = $fileSize;
$rsp['sha1'] = $filesha1;

// print text_response($rsp, 200);
download_response($folderName, $fileName, $fileSize);

// echo "<br>link is <a href='http://grbsrv.opengribs.org/downloads/$folderName/$fileName.gz'>download</a>";
exit();

/////////////////////////////////////
//// helper functions
///////////////////////////////////
function text_response($message = null, $code = 200)
{
    header('Content-Type: text/plain');
	return "Sorry, openGribs grib server could not handle your request: " . $message;

}

function download_response($folder, $file, $size)
{
	if (file_exists("downloads/$folder/$file")) {
		header('Content-Description: File Transfer');
		header('Content-Type: application/octet-stream');
		header('Content-Disposition: attachment; filename="'.$file.'"');
		header('Expires: 0');
		header('Cache-Control: must-revalidate');
		header('Pragma: public');
		header('Content-Length: ' . $size);
		readfile("downloads/$folder/$file");
	}
	else {
		print text_response("File not found", 422);
	}
}

function do_atm_job ($model, $cycle, $qry, $dateStuff, $folderName, $fileName) {

	$days = $qry['days'];
	$interval  = $qry['intv'];
	$paramStr = $qry['par'];

	$mod = substr($model,0,3);

	if ($mod == "ico") {
		$gph = "DIST";
	} else {
		$gph = "HGT";
	}

	$params = explode('!', substr($paramStr,0,-1));
	// $params = str_split(paramStr);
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
				if ($model == "icon_eu_p06_" || $model == "arpege_eu_p10_") {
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
				$fstr .= ":CAPE:surface:|";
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
				// print text_response("Bad parameter", 400);
				// exit();
		}
	}
	// pop the last OR character from the filter string
	$fstr = substr($fstr, 0, -1);

	$filterStr = "'".$fstr."'";
	$rectangle = get_rectangle($qry);
	// echo "rectangle is $rectangle <br>";
	// echo "<br/>Filter string is $filterStr <br/>";

	$filePath = "../downloads/$folderName/$fileName";
	$endDate = $dateStuff['endDate'];
	$modCycle = "$model$cycle";
	
	// echo "Atm cycle is $cycle <br>";
	// $strttemp = $dateStuff['uRefDate'];
	// echo "Atm startFcst is $strttemp <br>";

	// give job to worker for atmosphere file
	// system("./getatm.sh $modCycle $interval $endDate $lon $lat $filterStr $filePath $cycle", $output);
	system("./getatm.sh $modCycle $interval $endDate $rectangle $filterStr $filePath $cycle", $output);

	// echo "$output <br/>";


}

function do_wave_job ($wmodel, $wcycle, $cycle, $qry, $dateStuff, $folderName, $fileName) {

	$days = $qry['days'];
	$interval  = $qry['intv'];
	$wParamStr = $qry['wpar'];

	$params = explode('!', substr($wParamStr,0,-1));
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
				// print text_response("Bad request", 400);
				// exit();
				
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
	$filePath = "../downloads/$folderName/$fileName";
	$wmodCycle = $wmodel.$wcycle;
	$endDate = $dateStuff['endDate'];
    // echo "wave startFcst is $startFcst <br>";
	// echo "wave cycle is $wcycle <br>";
	
	// give job to worker for wave file
	system("./getwave.sh $wmodCycle $interval $endDate $rectangle $filterStr $filePath $startFcst, $cycle ", $output);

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
	$arr = array('none', 'gfs_p25_', 'gfs_p50_', 'gfs_1p0_', 'icon_p25_', 'arpege_p50_', 'ecmwf_p50_', 'nam_conus_12km_', 'nam_pacific_12km_', 'nam_cacbn_12km_', 'icon_eu_p06_', 'arpege_eu_p10_');
	$warr = array('none', 'ww3_p50_', 'gwam_p25_', 'ewam_p05_');
	$w2 = array('gwam_p25_', 'ewam_p05_');
	$m = $q['model'];
	$wm = $q['wmdl'];
	$m3 = array('gfs_p25_', 'gfs_p50_', 'gfs_1p0_', 'nam_conus_12km_', 'nam_pacific_12km_', 'nam_cacbn_12km_', 'icon_eu_p06_', 'arpege_eu_p10_');
	$m2 = array('icon_p25_', 'arpege_p50_', 'ecmwf_p50_');
	$la1 = (int)$q['la1'];
	$la2 = (int)$q['la2'];
	$lo1 = (int)$q['lo1'];
	$la1 = (int)$q['la1'];
	$lo2 = (int)$q['lo2'];
	$intv = (int)$q['intv'];
	$cy = $q['cyc'];
	$c2 = array('00', '12', 'last');
	$c4 = array('00', '06', '12','18', 'last');
	
	// check for regional models at least partially in bounds
	if ( $wm == "ewam_p05_" && ($la1 > 66 || $la2 < 30 || $lo1 > 42 || $lo2 < -10.5) ) {
		print text_response("EWAM request out of bounds", 400);
		exit();
	}
	if ( $m == "nam_conus_12km_" && ($la1 > 61.31 || $la2 < 12.22 || $lo1 > -49.416 || $lo2 < -152.879) ) {
		print text_response("NAM_CONUS request out of bounds", 400);
		exit();
	}
	if ( $m == "nam_pacific_12km_" && ($la1 > 32.973 || $la2 < 8.133 || $lo1 > -140.084 || $lo2 < -170.0) ) {
		print text_response("NAM_PACIFIC request out of bounds", 400);
		exit();
	}
	if ( $m == "nam_cacbn_12km_" && ($la1 > 30.054 || $la2 < 0.138 || $lo1 > -60.148 || $lo2 < -100.0) ) {
		print text_response("NAM_CACBN request out of bounds", 400);
		exit();
	}
	if ( $m == "icon_eu_p06_" && ($la1 > 70.5 || $la2 < 29.5 || $lo1 > 45.0 || $lo2 < -23.5) ) {
		print text_response("ICON_EU request out of bounds", 400);
		exit();
	}
	if ( $m == "arpege_eu_p10_" && ($la1 > 72 || $la2 < 20 || $lo1 > 42 || $lo2 < -32) ) {
		print text_response("ARPEGE_EU request out of bounds", 400);
		exit();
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

?>