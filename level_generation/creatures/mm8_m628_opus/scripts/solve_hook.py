import os
HOOK = tuple(float(x) for x in os.environ.get('HOOK', '.128 .019 .0225').split())   # where the string lies in the draw hand: along, palm, thumb
