# astro.py



Display celestial bodies on a 2D canvas using altitude and azimuth data from astronomyAPI.com.

It only works in Northern Hemisphere locations with the observer in Barcelona (for now).



It requires the api key (app id \& app secrete) from Astronomy API to run it. 

It requires a file named astrogui.key with these two lines:

&nbsp;  app\_id=...

&nbsp;  app\_secret=...

![astrogui](screenshot.jpg)

Credits to Astronomy API https://astronomyapi.com/

MRS 202601.


## Web version (for mobile / iOS)

The `web/` folder holds the same star map on an HTML canvas. Tap a body to see its altitude and azimuth.

All positions are computed in the browser with [astronomy-engine](https://github.com/cosinekitty/astronomy) (MIT license, vendored as `web/static/astronomy.browser.min.js`). The web version makes no API calls and needs no credentials. Its positions can differ slightly from astronomyapi.com (up to about 0.5 degrees in altitude, measured against `ephem`).

The slider moves the time from -12 h to +12 h, and the bodies move while you drag it.

Run locally (Python standard library only, nothing to install):

&nbsp;  python web/app.py

Then open http://localhost:8080. To view it on an iPhone, connect it to the same Wi-Fi network and open `http://<your-PC-IP>:8080` in Safari. You may need to allow Python through the Windows firewall.

## Next

- Get the place of the observer, and calculate accordingly.
- Put in a serverless service.
