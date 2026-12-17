"""Builds the Codex inputs for G4 (CODEX_BRIEF.md): two reference sheets from the shipped Obsidian art.

refs/refs_frame.png: the basebar capture's right end (the zone the compartment goes in), the frame pieces, the socket
ornament and the implant sockets. refs/refs_buttons.png: the HUD studs, the touch plates and the action
illustrations (style authority for the rims and the five command pictures).
"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
REPO = STUDY.parents[2]
SRC = REPO / 'assets_source/engine/icons_x2'
OUT = HERE / 'refs'


def sheet(items, cell, cols, bg=(58, 62, 58, 255)):
    rows = (len(items) + cols - 1) // cols
    im = Image.new('RGBA', (cols * cell[0], rows * cell[1]), bg)
    for i, piece in enumerate(items):
        piece = piece.copy()
        piece.thumbnail((cell[0] - 16, cell[1] - 16), Image.LANCZOS)
        x = (i % cols) * cell[0] + (cell[0] - piece.width) // 2
        y = (i // cols) * cell[1] + (cell[1] - piece.height) // 2
        im.alpha_composite(piece, (x, y))
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    capture = Image.open(STUDY / 'bg/party_1600x900.jpg').convert('RGBA')
    # the right end of the five-member bar at 1600 x 900: last portrait, inner border, socket ornament
    bar_end = capture.crop((1040, 690, 1300, 900)).resize((520, 420), Image.LANCZOS)
    whole_bar = capture.crop((300, 690, 1300, 900))
    pieces = [Image.open(SRC / f'obsidian_frame_{n}.png').convert('RGBA')
              for n in ('tl', 'top', 'tr', 'left', 'right', 'bl', 'bottom', 'br')]
    ornament = Image.open(SRC / 'obsidian_party_endcap_socket.png').convert('RGBA')
    sockets = [Image.open(SRC / f'obsidian_implant_socket_{n}.png').convert('RGBA') for n in ('open', 'locked')]

    frame = Image.new('RGBA', (1040, 1040), (58, 62, 58, 255))
    frame.alpha_composite(whole_bar, (20, 10))
    frame.alpha_composite(bar_end, (20, 240))
    frame.alpha_composite(sheet([ornament] + sockets, (160, 400), 3), (560, 240))
    frame.alpha_composite(sheet(pieces, (120, 120), 8), (40, 670))
    ImageDraw.Draw(frame).text((24, 1010), 'top: the basebar; middle: its right end, the socket ornament, sockets;'
                               ' bottom: frame pieces', fill=(230, 220, 190, 255))
    frame.save(OUT / 'refs_frame.png')

    names = ['obsidian_hud_stud', 'obsidian_hud_stud_hover', 'obsidian_touch_normal', 'obsidian_touch_active',
             'obsidian_touch_pressed', 'obsidian_hud_medallion_rim', 'obsidian_action_attack',
             'obsidian_action_cast', 'obsidian_action_pause', 'obsidian_action_talk', 'obsidian_action_hand',
             'obsidian_action_quickcast']
    buttons = sheet([Image.open(SRC / f'{n}.png').convert('RGBA') for n in names], (200, 200), 6)
    buttons.save(OUT / 'refs_buttons.png')
    # the first round's five order pictures (CODEX_BRIEF_GLYPHS.md input 3)
    round1 = [Image.open(HERE / 'raw' / f'glyph_{n}.png').convert('RGBA')
              for n in ('attack', 'defend', 'stay', 'follow', 'recall')]
    sheet(round1, (220, 220), 5).save(OUT / 'refs_glyphs_round1.png')
    print('wrote', OUT / 'refs_frame.png', OUT / 'refs_buttons.png', OUT / 'refs_glyphs_round1.png')


if __name__ == '__main__':
    main()
