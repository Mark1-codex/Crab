import sys
import os
import termios
import time
import signal
import subprocess
import keyboard as kb

from logo import outputlogo
from rich.console import Console
from rich.panel import Panel
from pathlib import Path as pth

console = Console()
sf = pth.home()
selected_items = set()
VIEWPORT_SIZE = 15
view_start = 0
sfi = sorted(os.listdir(sf))
citm = sfi[0] if sfi else ""

def clear_buffer():
    termios.tcflush(sys.stdin, termios.TCIOFLUSH)

# Handler for smooth closing on signal interrupt
def sigclosehandler(sig, frame):
    os.system("clear")
    sys.exit(0)
signal.signal(signal.SIGINT, sigclosehandler)

def render():
    os.system("clear")
    global sf, sfi, citm, view_start, selected_items
    
    view_end = view_start + VIEWPORT_SIZE
    file_lines = []
    
    if not sfi:
        file_lines.append("No items in this directory!")
    else:
        show_boxes = len(selected_items) > 0
        for i in range(view_start, min(view_end, len(sfi))):
            item = sfi[i]
            item_path = sf / item
            emoji = "[DIR]" if item_path.is_dir() else "[FILE]"
            marker = '>' if item == citm else ' '
            if show_boxes:
                sel = '[x]' if item in selected_items else '[ ]'
                file_lines.append(f"{marker} {sel} {emoji} {item}")
            else:
                file_lines.append(f"{marker} {emoji} {item}")
                
    console.print(Panel("\n".join(file_lines), title=str(sf)))

def update(direction):
    global citm, sf, sfi, view_start
    if direction == "parent":
        sf = sf.parent
        sfi = sorted(os.listdir(sf))
        citm = sfi[0] if sfi else ""
        view_start = 0
    else:
        if not sfi: return
        idx = sfi.index(citm)
        if direction == "up":
            idx = (idx - 1) % len(sfi)
        elif direction == "down":
            idx = (idx + 1) % len(sfi)
        citm = sfi[idx]
        
        if idx < view_start: view_start = idx
        elif idx >= view_start + VIEWPORT_SIZE: view_start = idx - VIEWPORT_SIZE + 1
        
    render()

def toggle_select():
    global citm, selected_items
    if citm in selected_items: selected_items.remove(citm)
    else: selected_items.add(citm)
    render()
# Following 2 functions stop the rich panel from visually breaking when bypassing viewport
def goup():
    update("up")
    update("down")
    os.system("clear")
    update("up")

def godown():
    update("down")
    update("up")
    os.system("clear")
    update("down")

def enter():
    global sf, citm, sfi, view_start
    target = sf / citm
    if target.is_dir():
        sf = target
        sfi = sorted(os.listdir(sf))
        citm = sfi[0] if sfi else ""
        view_start = 0
        render()
    elif target.is_file():
        kb.unhook_all()
        os.system(f"vi '{target}'")
        rehook()
        render()

def delete_item():
    global sf, citm, sfi, selected_items
    kb.unhook_all()
    items = selected_items if selected_items else {citm}
    for item in items: os.system(f"rm -rf '{sf / item}'")
    selected_items.clear()
    sfi = sorted(os.listdir(sf))
    citm = sfi[0] if sfi else ""
    rehook()
    render()

def copy_items():
    global sf, citm, selected_items, sfi
    kb.unhook_all()
    clear_buffer()
    dest = input("Copy to: ")
    items = selected_items if selected_items else {citm}
    for item in items: os.system(f"cp -r '{sf / item}' '{dest}'")
    selected_items.clear()
    rehook()
    render()

def move_items():
    global sf, citm, selected_items, sfi
    kb.unhook_all()
    clear_buffer()
    dest = input("Move to: ")
    items = selected_items if selected_items else {citm}
    for item in items: os.system(f"mv '{sf / item}' '{dest}'")
    selected_items.clear()
    sfi = sorted(os.listdir(sf))
    rehook()
    render()

def jump_to():
    global sf, sfi, citm, view_start
    kb.unhook_all()
    clear_buffer()
    path = input("Enter path: ")
    if os.path.isdir(path):
        sf = pth(path)
        sfi = sorted(os.listdir(sf))
        citm = sfi[0] if sfi else ""
        view_start = 0
    rehook()
    render()

def create_item():
    global sf, sfi
    kb.unhook_all()
    clear_buffer()
    name = input("Name (end with / for dir): ")
    if name.endswith("/"): (sf / name).mkdir(parents=True, exist_ok=True)
    else: (sf / name).touch()
    sfi = sorted(os.listdir(sf))
    rehook()
    render()

def find_item():
    global sf
    os.system("clear")
    kb.unhook_all()
    clear_buffer()
    print("Search in this folder (l) or on this computer (g)?")
    searchopt = input(" > ")
    if searchopt == "l":
        print("Enter the search query: ")
        query = input(" > ")
        # Recursively search all files and folders inside sf matching the query
        paths_list = [str(path) for path in sf.glob(f"**/*{query}*") if "->" not in str(path)]
        if not paths_list:
            print("No items found!")
        else:
            print(f"Found {len(paths_list)} items:")
            for i in paths_list:
                print(i)
    elif searchopt == "g":
        print("Enter the search query: ")
        query = input(" > ")
        result = subprocess.run(
            f'tree -fi  / | grep -i {query} | grep -v "->"',
            shell=True,
            capture_output=True,
            text=True
        )
        result = result.stdout
        if result == "":
            print("No items found!")
        else:
            paths_list = [line for line in result.splitlines() if line]
            print(f"Found {len(paths_list)} items:")
            for i in paths_list:
                print(i)
    else:
        print("No such option.")
    print("Press shift+ctrl to return to file manager.")
    rehook()
def showinfo():
    global sf, citm
    os.system("clear")
    kb.unhook_all()
    clear_buffer()
    item_path = sf / citm
    stat = item_path.stat()
    info = [
        f"Name: {item_path.name}",
        f"Full Path: {item_path}",
        f"Type: {'Directory' if item_path.is_dir() else 'File'}",
        f"Size: {stat.st_size / 1024:.2f} KB",
        f"Modified: {time.ctime(stat.st_mtime)}"
    ]
    info_text = "\n".join(info)
    console.print(Panel(info_text, title="Information about selected item"))
    print("Press shift+ctrl to return to file manager.")
    rehook()
def display_title_screen():
    os.system("clear")
    logo.outputlogo()
def rehook():
    kb.unhook_all()
    kb.add_hotkey("up", goup)
    kb.add_hotkey("down", godown)
    kb.add_hotkey("shift+ctrl", lambda: update(""))
    kb.add_hotkey("shift+ctrl+0", display_title_screen)
    kb.add_hotkey("alt", enter)
    kb.add_hotkey("space", toggle_select)
    kb.add_hotkey("ctrl+alt", lambda: update("parent"))
    kb.add_hotkey("ctrl+d", delete_item)
    kb.add_hotkey("ctrl+c", copy_items)
    kb.add_hotkey("ctrl+m", move_items)
    kb.add_hotkey("ctrl+j", jump_to)
    kb.add_hotkey("ctrl+n", create_item)
    kb.add_hotkey("ctrl+f", find_item)
    kb.add_hotkey("ctrl+i", showinfo)
if __name__ == "__main__":
    render()
    os.system("clear")
    outputlogo()
    rehook()
    kb.wait()
