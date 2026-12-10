<?php
/////////////////////////////////////////////
// This script returns a json object with the 
// current XyGrib version
////////////////////////////////////////////
// echo "running getstatus.php<br>";

$ver["version"] = "1.2.6";

header('Content-Type: application/json');
print json_encode($ver);


?>
