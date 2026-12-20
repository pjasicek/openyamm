"""Front, three-quarter and lateral checks of the striped padding."""
from plates import *
images=layers()
grid('rolls',3,[(f'{look}   /   {angle}°',render(model(),images,angle,[212,0,1363],257,365,333,look,tilt=9))
                 for look in (looks[0],looks[2],looks[8]) for angle in (0,38,86)])
