"""Theme `reef`: Pelagia's coral reef: rose coral rock, teal weed (jungle's painters); the toxic tide glows green-teal."""
from reskin import derive

globals().update(derive('jungle', {'BR': 'rose', 'TN': 'tan', 'GR': 'teal', 'OL': 'teal', 'LI': 'cyan', 'VI': 'blue'}, liquid=('teal', 'lime', True, 41)))
