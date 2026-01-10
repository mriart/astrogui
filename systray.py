# Work in progress...


import pystray
from PIL import Image
import threading
import tkinter as tk

def on_clicked(icon, item):
    """Callback function for menu items."""
    if str(item) == "Exit":
        icon.stop()
    else:
        print(f"Clicked on {item}")
        # Create the main window
        window = tk.Tk()
        window.title("Linux Python Window")
        window.geometry("400x200")
        label = tk.Label(window, text="Hello! This is a window in Linux.", font=("Arial", 14))
        label.pack(expand=True)

        # Handle window close button
        def on_closing():
            window.destroy()
        
        window.protocol("WM_DELETE_WINDOW", on_closing)

        # Start the application's event loop
        window.mainloop()

# 1. Load the image
# Make sure 'moonfull.png' exists in your folder
image = Image.open("moonfull.png")

# 2. Define the Menu
menu = pystray.Menu(
    pystray.MenuItem("Say Hello", on_clicked),
    pystray.MenuItem("Exit", on_clicked)
)

# 3. Create the Icon
icon = pystray.Icon("TestIcon", image, "My App Name", menu)

# 4. Run the icon
# .run() is blocking, so use it at the end of your script
icon.run()
