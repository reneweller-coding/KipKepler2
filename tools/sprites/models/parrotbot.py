"""parrotbot: part 1's hoverdrone model in the colours of part 2 (models/_derive.py) -- robot parrot (episode 4 flier, box 26 x 18)."""
from models._derive import derive

globals().update(derive('hoverdrone', 'parrotbot', {'steel': 'red', 'slate': 'crimson', 'teal': 'lime', 'cyan': 'yellow', 'red': 'magenta', 'crimson': 'purple'}))
