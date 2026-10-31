"""echoeye: part 1's lasereye model in the colours of part 2 (models/_derive.py) -- Echo eye beam (episode 4 beamer, box 28 x 28)."""
from models._derive import derive

globals().update(derive('lasereye', 'echoeye', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
