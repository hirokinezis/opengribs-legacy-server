<?php
/////////////////////////////////////////////
// This script returns a json object with the 
// status of all models
////////////////////////////////////////////
// echo "running getstatus.php<br>";

$models = array( "gfs",
				 "ico",
				 "arp",
				 "ecm",
				 "ww3",
				 "gwa",
				 "nco",
				 "ncb",
				 "npa",
				 "ice",
				 "are",
				 "aro",
				 "ewa"
				 );
				 
$allModelsStatus = [];

foreach ($models as $mod)
{
	$modStatus = [];
	// $modStatus["name"] = $mod;
	// open model status file
	$file = fopen("status/".$mod."_status.txt", "r");
	// read data lines
	$modStatus["last_cycle"] = rtrim(fgets($file));
	$modStatus["reference"] = rtrim(fgets($file));
	$modStatus["posted_at"] = rtrim(fgets($file));
	$tmp = explode(";", rtrim(fgets($file)));
	$modStatus["status"] = $tmp[0];
	$modStatus["eta"] = $tmp[1];
	// close file
	fclose($file);
	// add model status to return value
	$allModelsStatus[$mod] = $modStatus;
}
header('Content-Type: application/json');
// var_dump($allModelsStatus);		
print json_encode($allModelsStatus);


?>
