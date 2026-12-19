"""Only the leather return of a shoulder plate may overlap its own shirt."""
import numpy as np

def surfaces(T):
    # The original index ranges are stable through the sleeve graft.
    low,high=T.min(1),T.max(1)
    plates=(low>=4975)&(high<5223)
    shirt=((low>=4371)&(high<4943))|((low>=1772)&(high<1868))|((low>=2542)&(high<2638))
    shirt|=(high>=4371)&(high<4943)&(low>=1772)&(low<2638)
    return plates,shirt
