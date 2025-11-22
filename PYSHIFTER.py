import pygame
import time
import pyautogui

import ctypes
from ctypes import wintypes
import time

#ak nie je zaradena rychlost tak bude posielat brzdu ale iba ak nie je zaradena rychlost dlhsie ako 5 sekund.
#hra pozna iba shift +1 alebo -1.
#prehadzovanie z nizsei rychlosti do vyssei posle shit +1 abs(a-b) krat, opacne shift -1.
#0: RaspberryPi Pico
#1: Thrustmaster T150 Racing Wheel

pygame.init()
pygame.joystick.init()

user32 = ctypes.WinDLL('user32', use_last_error=True)

INPUT_MOUSE    = 0
INPUT_KEYBOARD = 1
INPUT_HARDWARE = 2

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP       = 0x0002
KEYEVENTF_UNICODE     = 0x0004
KEYEVENTF_SCANCODE    = 0x0008

MAPVK_VK_TO_VSC = 0

# C struct definitions

wintypes.ULONG_PTR = wintypes.WPARAM

class MOUSEINPUT(ctypes.Structure):
    _fields_ = (("dx",          wintypes.LONG),
                ("dy",          wintypes.LONG),
                ("mouseData",   wintypes.DWORD),
                ("dwFlags",     wintypes.DWORD),
                ("time",        wintypes.DWORD),
                ("dwExtraInfo", wintypes.ULONG_PTR))

class KEYBDINPUT(ctypes.Structure):
    _fields_ = (("wVk",         wintypes.WORD),
                ("wScan",       wintypes.WORD),
                ("dwFlags",     wintypes.DWORD),
                ("time",        wintypes.DWORD),
                ("dwExtraInfo", wintypes.ULONG_PTR))

    def __init__(self, *args, **kwds):
        super(KEYBDINPUT, self).__init__(*args, **kwds)
        # some programs use the scan code even if KEYEVENTF_SCANCODE
        # isn't set in dwFflags, so attempt to map the correct code.
        if not self.dwFlags & KEYEVENTF_UNICODE:
            self.wScan = user32.MapVirtualKeyExW(self.wVk,
                                                 MAPVK_VK_TO_VSC, 0)

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = (("uMsg",    wintypes.DWORD),
                ("wParamL", wintypes.WORD),
                ("wParamH", wintypes.WORD))

class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = (("ki", KEYBDINPUT),
                    ("mi", MOUSEINPUT),
                    ("hi", HARDWAREINPUT))
    _anonymous_ = ("_input",)
    _fields_ = (("type",   wintypes.DWORD),
                ("_input", _INPUT))

LPINPUT = ctypes.POINTER(INPUT)

def _check_count(result, func, args):
    if result == 0:
        raise ctypes.WinError(ctypes.get_last_error())
    return args

user32.SendInput.errcheck = _check_count
user32.SendInput.argtypes = (wintypes.UINT, # nInputs
                             LPINPUT,       # pInputs
                             ctypes.c_int)  # cbSize

def PressKey(hexKeyCode):
    x = INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=hexKeyCode))
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))

def ReleaseKey(hexKeyCode):
    x = INPUT(type=INPUT_KEYBOARD,
              ki=KEYBDINPUT(wVk=hexKeyCode,
                            dwFlags=KEYEVENTF_KEYUP))
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))
    

def visu(shift):

    p = []

    for i in range(7):
        if i == shift:
            p.append("X")
        else:
            p.append(" ")
            
    shifter = f'''

 ({p[1]})  ({p[3]})  ({p[5]})
  |    |    |
  +---({p[0]})---+
  |    |    |
 ({p[2]})  ({p[4]})  ({p[6]})

'''

    print(shifter)

def get_shift(rpi):
    
    if rpi.get_button(3) > 0:
        return 1
    elif rpi.get_button(4) > 0:
        return 2
    elif rpi.get_button(2) > 0:
        return 3
    elif rpi.get_button(5) > 0:
        return 4
    elif rpi.get_button(1) > 0:
        return 5
    elif rpi.get_button(7) > 0:
        return 6

    return 0

def set_shift(shift):
    
    global NFS_SHIFT
    
    print('send key >>>>>>>>>>>>>>>>>>>>>>>>>')

    if shift == 0:
        return 0

    if shift > NFS_MAX_SHIFT:
        shift = 0
        
    count = abs(shift - NFS_SHIFT)
    delay = 0.044
    if count > 1:
        delay = 0.30
    
    if shift > NFS_SHIFT:
        for i in range(count):
            PressKey(VK_NFS_SHIFT_UP)
            time.sleep(0.055)
            ReleaseKey(VK_NFS_SHIFT_UP)
            NFS_SHIFT += 1
            time.sleep(delay)
    elif shift < NFS_SHIFT:
        for i in range(count):
            PressKey(VK_NFS_SHIFT_DOWN) # S
            time.sleep(0.055)
            ReleaseKey(VK_NFS_SHIFT_DOWN) # S
            NFS_SHIFT -= 1
            time.sleep(delay)

def set_break():
    PressKey(VK_NFS_BREAK)

def unset_break():
    ReleaseKey(VK_NFS_BREAK)

def run(t):
    
    #axes 1 = brzda [1.0,-1.0]
    #axes 3 = spojka [1.0,-1.0] 
    #buton 0 = shift down <0;1>
    #buton 1 = shift up <0;1>

    joystick_count = pygame.joystick.get_count()
    print(f"Počet nájdených joystickov: {joystick_count}")

    for i in range(joystick_count):
        j = pygame.joystick.Joystick(i)
        j.init()
        print(f"{i}: {j.get_name()}")

        if "RaspberryPi" in j.get_name():
            rpi = pygame.joystick.Joystick(i)
            rpi.init()
            print(f'[+] Init {j.get_name()} OK')
        elif "" in j.get_name():
            wheel = pygame.joystick.Joystick(i)
            wheel.init()
            print(f'[+] Init {j.get_name()} OK')

    timer = 0
    shift = get_shift(rpi)
    actual_shift = shift
    print(shift)
    clutch = False

    while( actual_shift != NFS_SHIFT ):
        input('Set shift to position 1 and press Enter...')
        pygame.event.pump()
        shift = get_shift(rpi)
        actual_shift = shift
        

    while True:
        pygame.event.pump()

##        # --- OSI Thrustmaster ---
##        print("AXES:")
##        for a in range(wheel.get_numaxes()):
##            print(f"  Axis {a}: {wheel.get_axis(a):.3f}")
        

##        # --- TLAČIDLÁ RaspberryPi ---
##        print("\nBUTTONS:")
##        for b in range(rpi.get_numbuttons()):
##            print(f"  Button {b}: {rpi.get_button(b)}")

##        # --- D-PAD / HAT ---
##        print("\nHATS:")
##        for h in range(j.get_numhats()):
##            print(f"  Hat {h}: {j.get_hat(h)}")

        #print("\n---------------------\n")
        
##        print(f"  1: {rpi.get_button(3):.3f}")
##        print(f"  2: {rpi.get_button(4):.3f}")
##        print(f"  3: {rpi.get_button(2):.3f}")
##        print(f"  4: {rpi.get_button(5):.3f}")
##        print(f"  5: {rpi.get_button(1):.3f}")
##        print(f"  R: {rpi.get_button(7):.3f}")

        clutch_value = wheel.get_axis(3)
        print(f"  Clutch: {clutch_value}")
        print(f"  break: {timer}")
        if clutch_value < -0.4:
            clutch = True
        elif clutch_value > 0.4:
            if clutch:
                shift = get_shift(rpi)
                clutch = False
                set_shift(shift)
        print(clutch)

        actual_shift = get_shift(rpi)
        if actual_shift != shift:
            print('nimo')

        if actual_shift != shift and clutch == False:
            
            if actual_shift > 0:
                print('mimo bez spojky BREAK')
            else:
                print('mimo bez spojky NEUTRAL')
            
        

        if shift == 0:
            timer += t
        elif actual_shift == 0:
            timer += t
        else:
            timer = 0
            unset_break()
            
        if timer > 5:
            print('brzda')
            set_break()
        

        visu(shift)
        print(f'NFS_SHIFT: {NFS_SHIFT}')
        time.sleep(0.1)

#https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
NFS_SHIFT = 1
NFS_MAX_SHIFT = 5
VK_NFS_BREAK = 0x42 # B
VK_NFS_SHIFT_UP = 0x57 # W
VK_NFS_SHIFT_DOWN = 0x53 # S
run(0.10)





