# OpenGribs Legacy Server

David Gal provided the original OpenGribs server sources for publication.

- `Front_End_Server_root` contains the HTTP handlers and scripts that serve GRIB files to XyGrib.
- `Back_end_Factory_Code_and_Folders` contains the scripts that download and process forecast data and extract GRIB subsets.

## Architecture notes from David Gal

The original service at `opengribs.org/grbsrv` ran on a single server. As request volume grew beyond what that server could handle, David split the workload between a delivery server and a separate factory server.

1. The delivery server receives XyGrib requests in [`getmygribs2.php`](Front_End_Server_root/grbsrv/getmygribs2.php). It calls [`getatm22.sh`](Front_End_Server_root/grbsrv/getatm22.sh) for atmospheric data, [`getwave22.sh`](Front_End_Server_root/grbsrv/getwave22.sh) for wave data, or both.
2. Those scripts call [`atm_remote_script.sh`](Back_end_Factory_Code_and_Folders/david_xygrib_stuff/xygrib/remote/atm_remote_script.sh) and [`wave_remote_script.sh`](Back_end_Factory_Code_and_Folders/david_xygrib_stuff/xygrib/remote/wave_remote_script.sh) over SSH. The running copies are in `/home/<user>/xygrib/remote` on the factory server. The copies in the front-end web root were unused.
3. The factory extracts the requested GRIB subsets and sends them back to the front end with rsync. If the request includes both atmosphere and wave data, the front end concatenates the returned files for download.
4. The factory also runs scheduled model downloads and post-processes some datasets for XyGrib. The [factory crontab](Back_end_Factory_Code_and_Folders/david_xygrib_stuff/xygrib/crontab.txt) records the historical schedule.
5. The factory generates status reports for available models and sends them to the front end's [`status` directory](Front_End_Server_root/grbsrv/status). XyGrib uses those reports in its server status window.

## Historical dependencies

The ECMWF downloader reads its credentials from `ECMWF_FTP_USER` and `ECMWF_FTP_PASSWORD`. The Météo-France download scripts read `METEOFRANCE_API_TOKEN`. Some historical scripts use Python 2 syntax.

The historical scripts expect tools such as `cnvgrib`, `degrib`, and `wgrib`. Install these separately.

Licensed under the [GNU General Public License, version 3](LICENSE).
