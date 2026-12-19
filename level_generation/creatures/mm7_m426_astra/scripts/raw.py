from daylight import *
angles=[0,-34,90,-90,145,180]
def heads(tier):
    return [render3(parts('neutral',tier=tier),a,(540,600),364,(0,-22,1603)) for a in angles]
if __name__=='__main__':
    board('raw_head',zip(heads('raw'),[f'Meshy   {a}°' for a in angles]),3)
    board('raw_body',[(render3(parts(tier='raw'),a,(440,920)),f'Meshy   {a}°') for a in (0,-48,90,180)],4)
