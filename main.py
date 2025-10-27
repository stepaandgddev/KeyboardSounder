import keyboard
import pygame
import random
from tkinter import *
from tkinter import ttk
from tkinter.filedialog import askopenfilename
import pystray
from PIL import Image
import threading
import sys
import mouse

image = Image.open("static/icon.png")
root = Tk()

canWork = True
isCustom = False
isClassic = False
isMouse = False

pygame.mixer.init()

def showMenu():
    frm = ttk.Frame(root, padding=50)
    frm.grid()
    ttk.Label(frm, text="Keyboard/Mouse Sound-Customizer").grid(column=0, row=0)
    ttk.Label(frm, text="").grid(column=0, row=1)
    ttk.Button(frm, text="Play custom sound in click", command=playLoadedSounds).grid(column=0, row=2)
    ttk.Button(frm, text="Play main sounds (Keyboard)", command=playSystemSounds).grid(column=0, row=3)
    ttk.Button(frm, text="Play main sounds (Mouse)", command=playMouseSound).grid(column=0, row=4)
    ttk.Label(frm, text="").grid(column=0, row=5)
    ttk.Button(frm, text="Quit", command=quit_app).grid(column=0, row=6)
    root.mainloop()

def quit_app():
    global canWork
    canWork = False
    root.quit()
    root.destroy()
    icon.stop()
    sys.exit()

def after_click(icon, query):
    if str(query) == "Exit":
        quit_app()
    elif str(query) == "Show menu":
        root.after(0, show_menu_from_tray)

def show_menu_from_tray():
    root.deiconify()
    root.lift()
    root.focus_force()

def ShowStrayIcon():
    icon.run()

def playSystemSounds():
    global isClassic, isCustom, isMouse
    root.withdraw()
    isClassic = True
    isCustom = False
    isMouse = False
    t1 = threading.Thread(target=system_sounds_worker, daemon=True)
    t1.start()

def system_sounds_worker():
    global canWork, isClassic
    while canWork and isClassic:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN and canWork and isClassic:
            randomsndindex = random.randint(1, 3)
            try:
                pygame.mixer.music.load(f"sounds/sound{randomsndindex}.mp3")
                pygame.mixer.music.play(0)
            except:
                pass

def playLoadedSounds():
    file = askopenfilename(filetypes=[('Sound (mp3)', '*.mp3'), ('Sound (wav)', '*.wav'), ('Sound (ogg)', '*.ogg')])
    if not file:
        playSystemSounds()
        return
    
    global isCustom, isClassic, isMouse
    root.withdraw()
    isCustom = True
    isClassic = False
    isMouse = False
    t2 = threading.Thread(target=custom_sounds_worker, args=(file,), daemon=True)
    t2.start()

def custom_sounds_worker(file):
    global canWork, isCustom
    try:
        pygame.mixer.music.load(file)
    except:
        playSystemSounds()
        return
    
    while canWork and isCustom:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN and canWork and isCustom:
            try:
                pygame.mixer.music.play(0)
            except:
                pass

def playMouseSound():
    global isMouse, isClassic, isCustom
    root.withdraw()
    isMouse = True
    isClassic = False
    isCustom = False
    
    def on_click():
        if isMouse and canWork:
            try:
                pygame.mixer.music.load("sounds/clicks/click1.mp3")
                pygame.mixer.music.play(0)
            except:
                pass
    mouse.on_click(on_click)
    t3 = threading.Thread(target=mouse_sound_worker, daemon=True)
    t3.start()

def mouse_sound_worker():
    global canWork, isMouse
    while canWork and isMouse:
        import time
        time.sleep(0.1)

    mouse.unhook_all()

icon = pystray.Icon("KeySND", image, "Keyboard Sounder", menu=pystray.Menu(
    pystray.MenuItem("Show menu", after_click),
    pystray.MenuItem("Exit", after_click)))

tray_thread = threading.Thread(target=ShowStrayIcon, daemon=True)
tray_thread.start()

showMenu()