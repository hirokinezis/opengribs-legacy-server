# OpenGribs Legacy Server

David Gal provided the original OpenGribs server sources for publication.

- `Front_End_Server_root` contains the HTTP handlers and scripts that serve GRIB files to XyGrib.
- `Back_end_Factory_Code_and_Folders` contains the scripts that download and process forecast data and extract GRIB subsets.

This repository preserves the original two-server layout. The front end accepts client requests and sends atmospheric and wave requests to the factory over SSH. The factory extracts the requested subsets and transfers them back to the front end for delivery.

The ECMWF downloader reads its credentials from `ECMWF_FTP_USER` and `ECMWF_FTP_PASSWORD`. The Météo-France download scripts read `METEOFRANCE_API_TOKEN`. Some historical scripts use Python 2 syntax.

The historical scripts expect tools such as `cnvgrib`, `degrib`, and `wgrib`. Install these separately.

Licensed under the [GNU General Public License, version 3](LICENSE).
