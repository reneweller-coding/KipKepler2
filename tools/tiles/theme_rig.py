"""Theme `rig`: The gas rigs under Nimbus: rusty olive plating and pipes (foundry's painters); pools of burning fuel."""
from reskin import derive

globals().update(derive('foundry', {'GY': 'olive', 'SL': 'slate', 'BR': 'brown', 'ST': 'brown'}, liquid=('orange', 'yellow', True, 37)))
