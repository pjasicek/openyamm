"""World-space offset of the unused Neck pivot, in mm at 60 Hz. Head translation cancels it at rest."""
import numpy as np

# Each interval fades in, holds through the close pass, then fades out.
curves={
    'Walking': [(30,35,36,41,7,0,0),(37,46,49,59,0,-33,0)],
    'Jog': [(7,14,15,22,0,-40,0)],
    'Attack': [(27,35,41,48,-18,-3,19),(46,50,67,73,0,-46,0),(60,67,68,73,26,0,0)],
    'Cast': [(6,12,15,21,0,11,0),(23,33,36,48,0,-39,0),(55,59,59,63,0,0,4)],
    'Hit': [(3,7,12,16,0,-44,0),(11,20,21,28,36,-135,69),(21,23,23,28,0,10,0),(25,33,34,41,71,0,0)]
}
def pivot(role,tick):
    result=np.zeros(3)
    for a,b,c,d,x,y,z in curves[role]:
        t=max(0,min(1,(tick-a)/(b-a),(d-tick)/(d-c)))
        result+=np.array([x,y,z])*t*t*(3-2*t)
    return result
