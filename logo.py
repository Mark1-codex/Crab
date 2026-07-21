from rich import print as logoprint
from rich.panel import Panel
def outputlogo():
    raw_to_print = r"""
   ______           __       
  / ____/________ _/ /_      Crab 0.1.0 file manager
 / /   / ___/ __ `/ __ \     Made by Mark Kapkan
/ /___/ /  / /_/ / /_/ /     
\____/_/   \__,_/_.___/      Press shift+ctrl to begin
    """
    logoprint(Panel.fit(raw_to_print))
