# astro.py
# 
# Display celestial bodies on a 2D canvas using altitude and azimuth data from astronomyAPI.com.
# It only works in Northern Hemisphere locations with the observer in Barcelona (for now).
# It requires the api key (app id & app secrete) from Astronomy API to run it. 
# It requires a file named astrogui.key with these two lines:
#    app_id=...
#    app_secret=...
#
# Credits to Astronomy API https://astronomyapi.com/
# MRS 202601.


import os
import tkinter as tk
import http.client
import base64
import json
from datetime import datetime
import math


# *** Init ***
lat, long = 41.3874, 2.1686  # Barcelona, Spain

bodies = {} # Static, represents the astro data from the API. Is a dict of tuples -> {"mars": (altitude, azimuth), ...} 
body_locations = []  # Dynamic (when changing window size) list of body locations in canvas, for hover detection.  Is a list of dicts -> [{"id": "mars", "x": 100, "y": 200, "r": 8, "alt": 45.2, "azi": 180.5}, ...]   
moon_phase = "" # Moon phase utf8 char. If waxing (crescent): \U0000263D, if waning (decrescent): \U0000263E

# Open the file and read lines, storing them in a dictionary. First, get the absolute path of the current script
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    key_file_path = os.path.join(script_dir, 'astrogui.key')
    keys = {}
    with open(key_file_path, 'r') as f:
        for line in f:
            if '=' in line:
                name, value = line.strip().split('=')
                keys[name] = value
    app_id = keys.get('app_id')
    app_secret = keys.get('app_secret')
    print(f"ID: {app_id}\nSecret: {app_secret}\n")
except Exception as e:
    print(f"Error reading keys.txt: {e}")
    print("It requires a file named astrogui.key with two lines:\napp_id=...\napp_secret=...\nGet them at https://astronomyapi.com/")
    exit(1)

# Setup HTTP Basic Auth for connection
userpass = f"{app_id}:{app_secret}"
authString = base64.b64encode(userpass.encode()).decode()
headers = { 'Authorization': "Basic " + authString }
conn = http.client.HTTPSConnection("api.astronomyapi.com")


# *** Functions ***
def fetch_bodies():
    """Fetch celestial bodies data from the API"""
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H%%3A%M%%3A%S")
    formatted_string = f"from_date={date_str}&to_date={date_str}&time={time_str}"
    
    global bodies
    global moon_phase
    bodies = {}
    moon_phase = ""

    try:
        conn.request("GET", f"/api/v2/bodies/positions?longitude={long}&latitude={lat}&elevation=1&{formatted_string}", headers=headers)
        res = conn.getresponse()
        data = res.read()
        obj = json.loads(data.decode("utf-8"))
        #print("API obj\n", obj, "\n")
        
        rows = obj.get("data", {}).get("table", {}).get("rows", [])
        for row in rows:
            cells = row.get("cells", [])
            if cells:
                body_id = cells[0].get("id")
                pos = cells[0].get("position", {}).get("horizontal", {})
                alt = pos.get("altitude", {}).get("degrees")
                azm = pos.get("azimuth", {}).get("degrees")
                if body_id != "earth":
                    bodies[body_id] = (float(alt), float(azm))
                if body_id == "moon":
                    # API returns an object like {"angel": .., "fraction": .., "string": "Waxing Crescent"}
                    moon_phase = cells[0].get("extraInfo", {}).get("phase", {}).get("string", "")
    except Exception as e:
        print(f"Error fetching data: {e}")
        return {}
    
    print("Fetched bodies:\n", bodies, "\n")
    print("Moon phase:", moon_phase, "\n")

def coordinates_from_alt_azi(altitude, azimuth, center_x, center_y):
    """Mapping azimuth/altitude to 2D space"""
    if azimuth <= 90: x = -azimuth
    elif azimuth <= 270: x = azimuth - 180
    else: x = 90 - (azimuth - 270)
    
    final_x = (x / 90) * center_x + center_x
    final_y = center_y - (altitude / 90) * (center_y)
    return final_x, final_y

def on_mouse_move(event):
    """ Shows the detailed tooltip when hovering of all bodies in range (if overlapping) """
    canvas.delete("tooltip")
    info = ""
    occurs = 0

    # Check for each body if mouse is hovering. It is cumulative, so may show multiple bodies
    for body in body_locations:
        dist = math.sqrt((event.x - body['x'])**2 + (event.y - body['y'])**2)
 
        if dist < body['r'] + 5: 
            info = info + f"{body['id'].upper()}\nAlt: {body['alt']:.2f}°\nAzi: {body['azi']:.2f}°\n"
            occurs += 1
            
    # Tooltip slightly offset from cursor. Check for right edge and bottom overflow
    if event.x + 15 + 96 < canvas.winfo_width():
        tx = event.x + 15
    else:
        tx = event.x - 15 - 96
    if event.y + 15 + occurs*3*10 < canvas.winfo_height():
        ty = event.y + 15
    else:
        ty = event.y - 15 - occurs*3*10

    # Draw Tooltip text if info is available
    if info != "":
        canvas.create_text(tx, ty, text=info, fill="cyan", anchor="nw", font=("Consolas", 8), tags="tooltip")

def draw_elements(event=None):
    canvas.delete("elements")
    canvas.delete("tooltip")
    
    global bodies, body_locations
    body_locations = [] 
    
    if event is None:
        fetch_bodies()

    w = event.width if event else canvas.winfo_width()
    h = event.height if event else canvas.winfo_height()
    cx, cy = w / 2, h / 2
    
    # Draw Grid/Axis
    canvas.create_line(cx, 0, cx, h, fill="red", dash=(4, 4), tags="elements")
    canvas.create_line(0, cy, w, cy, fill="red", dash=(4, 4), tags="elements")

    # Cardinal Labels
    canvas.create_text(10, cy + 10, text="E", fill="red", font=("Arial", 8), tags="elements")
    canvas.create_text(w - 10, cy + 10, text="W", fill="red", font=("Arial", 8), tags="elements")
    canvas.create_text(cx + 10, 10, text="S", fill="red", font=("Arial", 8), tags="elements")
    canvas.create_text(w-20, cy - 10, text="horizon", fill="red", font=("Arial", 8), tags="elements")
    
    # Draw Bodies and Labels
    for name, (alt, azi) in bodies.items():
        x, y = coordinates_from_alt_azi(alt, azi, cx, cy)
        radius = 6

        # Draw the planet and the label if applicable
        if name == "sun":
            canvas.create_text(x, y, text="\U0001F506", fill="yellow", font=("Arial", 22), tags="elements")
        elif name == "moon":
            if "Waxing" in moon_phase:
                canvas.create_text(x, y, text="\U0000263D", fill="yellow", font=("Arial", 18), tags="elements") # Waxing or crescent represented by utf8 U0000263D
            else:
                canvas.create_text(x, y, text="\U0000263E", fill="yellow", font=("Arial", 18), tags="elements") # Waning or decrescent represented by utf8 U0000263E
        elif name == "mars":
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill="red", outline="black", tags="elements")
            #canvas.create_text(x, y - (radius + 10), text=name, fill="white", font=("Arial", 8, "italic"), tags="elements")
        elif name == "saturn":
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill="white", outline="black", tags="elements")
            canvas.create_line(x - radius - 4, y, x + radius + 5, y, width=2, fill="white", tags="elements")
            #canvas.create_text(x, y - (radius + 10), text=name, fill="white", font=("Arial", 8, "italic"), tags="elements")
        else:
            canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill="white", outline="black", tags="elements")
            canvas.create_text(x, y - (radius + 10), text=name, fill="white", font=("Arial", 8, "italic"), tags="elements")
    
        # Store for Hover
        body_locations.append({
            'x': x, 'y': y, 'r': radius, 
            'id': name, 'alt': alt, 'azi': azi
        })


# *** Main ***
root = tk.Tk()
root.title("Star Map for Northern Hemisphere, Barcelona, now")
root.geometry("700x500")

canvas = tk.Canvas(root, bg="black", highlightthickness=0)
canvas.pack(side="top", fill="both", expand=True)

# Initial fetch and populate bodies{}, idem moon_phase
fetch_bodies()

canvas.bind("<Configure>", draw_elements)
canvas.bind("<Motion>", on_mouse_move)

button_frame = tk.Frame(root)
button_frame.pack(side="bottom", pady=10)

tk.Button(button_frame, text="Refresh", command=draw_elements).pack(side="left", padx=10, pady=5)
tk.Button(button_frame, text="Exit", command=root.destroy).pack(side="right", padx=10, pady=5)

root.mainloop()