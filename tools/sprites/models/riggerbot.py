"""riggerbot: part 1's trooper model in the colours of part 2 (models/_derive.py) -- rigger riding the platforms (episode 4 rider, box 24 x 42)."""
from models._derive import derive

globals().update(derive('trooper', 'riggerbot', {'violet': 'teal', 'purple': 'slate', 'cyan': 'yellow', 'teal': 'orange', 'slate': 'olive', 'steel': 'olive', 'blue': 'teal'}))
