"""brig: part 1's fabricator model in the colours of part 2 (models/_derive.py) -- brig hatch (episode 4 spawner, box 44 x 44)."""
from models._derive import derive

globals().update(derive('fabricator', 'brig', {'steel': 'brown', 'slate': 'slate', 'teal': 'magenta', 'cyan': 'magenta', 'yellow': 'yellow', 'orange': 'red'}))
