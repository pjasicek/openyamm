"""Strips of the native actions, enlarged: attack, death, hit (wi). python3 native_more.py"""
from native_sheet import *
r = P / 'review'
for a in ('wi', 'at', 'dy'): row([(a + k, im(f'dwa1{a}{k}0', None, 2)) for k in 'abcdef']).save(r / f'native_{a}.png')
