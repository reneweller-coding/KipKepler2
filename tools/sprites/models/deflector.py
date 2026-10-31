"""deflector: part 1's mirrorbot model in the colours of part 2 (models/_derive.py) -- pirate with a mirror shield (episode 4 mirror, box 24 x 40)."""
from models._derive import derive

globals().update(derive('mirrorbot', 'deflector', {'violet': 'crimson', 'purple': 'purple', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'brown', 'steel': 'tan', 'blue': 'red'}))
