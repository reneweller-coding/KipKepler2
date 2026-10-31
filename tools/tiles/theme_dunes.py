"""Theme `dunes`: Kharra's dunes: sand and sandstone (ice's painters, without the slippery ice); quicksand pools."""
from reskin import derive

globals().update(derive('ice', {'IC': 'tan', 'SL': 'brown', 'BL': 'orange', 'CY': 'yellow', 'ST': 'brown'}, liquid=('brown', 'tan', False, 47)))
