"""stormbuoy: part 1's wisp model in the colours of part 2 (models/_derive.py) -- floating ball of storm lightning (episode 1 floater, box 20 x 20)."""
from models._derive import derive

globals().update(derive('wisp', 'stormbuoy', {'ice': 'violet', 'cyan': 'magenta', 'blue': 'purple', 'teal': 'violet'}))
