"""sunturret: part 1's cryoturret model in the colours of part 2 (models/_derive.py) -- sun lens turret (episode 3 turret, box 26 x 26)."""
from models._derive import derive

globals().update(derive('cryoturret', 'sunturret', {'ice': 'tan', 'cyan': 'yellow', 'blue': 'orange', 'violet': 'orange', 'purple': 'brown', 'slate': 'brown', 'steel': 'tan', 'teal': 'olive', 'magenta': 'red'}))
