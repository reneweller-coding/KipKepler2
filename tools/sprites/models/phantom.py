"""phantom: part 1's blinker model in the colours of part 2 (models/_derive.py) -- Echo phantom (episode 4 blinker, box 24 x 36)."""
from models._derive import derive

globals().update(derive('blinker', 'phantom', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
