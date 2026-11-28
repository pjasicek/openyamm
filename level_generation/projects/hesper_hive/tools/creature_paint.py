"""Convert a frozen original-UV Meshy 4K paint into the Hesper creature's shared PBR maps and tier ramps."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("project", type=Path)
parser.add_argument("part", choices=("body", "crucible"))
parser.add_argument("--paint", required=True)
args = parser.parse_args()
project = args.project.resolve()
part = args.part
shared = project.parent / "claude_shared"
sys.path.insert(0, str(shared))
from gutter_fill import coverage, pad, uv_triangles
from region_variants import fit_ramps
from creature_ember_skin import fissures, skin_positions, smooth

meshy = project / "meshy" / args.paint
tex = project / "textures"
upload = project / "export" / f"{part}_upload.glb"
tri_uv = uv_triangles(str(upload))
covered = coverage(tri_uv, 1024, 1024)
family = project.name.removesuffix("_claude")


def sample(kind, size, mode):
    path = meshy / f"texture_urls_0_{kind}.png"
    return Image.open(path).convert(mode).resize((size, size), Image.Resampling.LANCZOS)


def write(array, label):
    array = np.asarray(array)
    path = tex / f"{part}_{label}.png"
    region = covered if array.shape[:2] == covered.shape else coverage(tri_uv, *array.shape[:2])
    Image.fromarray(pad(np.uint8(np.clip(array, 0, 255)), region)).save(path)
    return path


# Colour is sampled from the 4K paint once. AO smooths in the shared grade and remains available in ORM.
color_size = 2048
raw = tex / f"{part}_base_raw.png"
sample("base_color", color_size, "RGB").save(raw)
ao_file = tex / f"{part}_ao.png"
subprocess.run([sys.executable, shared / "grade_basecolor.py", "--ao", ao_file, "--fine", "1.0",
                "--local", ".3", "--ao-strength", ".5", "--contrast", "1.06", "--saturation", "1.15", raw],
               check=True)
graded = Image.open(raw.with_name(raw.stem + "_graded.png")).convert("RGB")
# Retain deep cavities while keeping non-emissive hide and the iron pot legible in a dark room.
col = np.asarray(graded, np.float32)
col += 10 * np.exp(-col / 27)
rgb = np.asarray(graded.resize((1024, 1024), Image.Resampling.LANCZOS), np.float32) / 255
r, g, b = rgb.transpose(2, 0, 1)
normal = np.asarray(sample("normal", 1024, "RGB"), np.float32) / 127.5 - 1
normal[..., 1] *= -1
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), .0001)
write((normal + 1) * 127.5, "normal")
rough = np.asarray(sample("roughness", 1024, "L"), np.float32) / 255
metal = np.asarray(sample("metallic", 1024, "L"), np.float32) / 255
ao = np.asarray(Image.open(ao_file).convert("L").resize((1024, 1024)), np.float32)
# The yellow-orange molten liquid and the bright exposed crevices carry emission. Purple Kreegan
# hide and the bright but neutral horn tips stay out of this channel.
heat = np.clip((r-.29)/.50,0,1) * np.clip((g-.12)/.31,0,1) * np.clip((g-b-.035)/.16,0,1)
heat = np.clip((heat - .1) / .9, 0, 1)
glow = np.clip((heat - .10) / .90, 0, 1) ** 1.12
if part == "body":
    # Keep the original paint's brushwork as the base. Both HD masters have darker red hide,
    # ivory claws and fine fissures concentrated around the chest, face and forearms.
    positions = skin_positions(upload,1024)
    glow, rim = fissures(positions, family, rgb)
    x, height, front = positions.transpose(2,0,1)
    ivory = smooth((g-.61*r)/.075)*smooth((g-b-.018)/.06)*smooth((g-.23)/.13)
    def up(mask):
        image=Image.fromarray(np.asarray(mask,np.float32))
        return np.asarray(image.resize((color_size,color_size),Image.Resampling.BILINEAR))[...,None]
    exposed = 1-up(ivory)
    col *= 1 - exposed*np.array([.23,.33,.31],np.float32)
    rim2, hot2 = up(rim), up(glow)
    col = col*(1-.57*rim2)+np.array([210,52,13])*.57*rim2
    col = col*(1-hot2)+np.array([255,151,43])*hot2
    rgb=np.asarray(Image.fromarray(np.uint8(np.clip(col,0,255))).resize(
        (1024,1024),Image.Resampling.LANCZOS),np.float32)/255
    heat=np.clip(glow*1.6,0,1)
write(col, "base")
share = 100 * float(np.mean(glow[covered] > .25))
print(f"{part} visible emission footprint {share:.2f}%")
write(glow * 255, "emission")
classes = np.ones(covered.shape, np.uint8)
warm = (r > b*1.13) & (r > g*1.09)
horn = (r > .30) & (g > .25) & (b > .12) & (g > r*.64) & (b > r*.42) & (heat < .23)
chitin = ~warm & ~horn
classes[chitin] = 4
classes[horn] = 5
if part == "crucible":
    classes[:] = 9
    classes[(r > g*1.26) & (b > g*.90)] = 4
    classes[horn] = 5
    classes[glow > .17] = 11
    rough = np.where(horn,.52, np.clip(.65*rough+.35*.7,.38,.89))
    metal = np.where((classes == 9) & (metal>.48),.65,0)
else:
    rough = np.where(horn, .43, np.where(chitin, .54, np.clip(.45*rough+.55*.83,.67,.9)))
    metal = np.zeros_like(rough)
classes[~covered] = 0
Image.fromarray(classes).save(tex / f"{part}_material_classes.png")
write(np.stack([ao, rough*255, metal*255], -1), "orm")

if part == "body":
    # Use the A paint's exact luma variation. B has dark red skin and yellow vents.
    # C and the boss keep the same anatomy and pattern under an ash hide and white-gold vents.
    # Hue and anatomy select each surface. Bone keeps the original paint in every tier.
    imp="cinderling" in family
    membrane=np.zeros_like(r)
    if imp:
        ax=np.abs(x)
        membrane=smooth((height-.89)/.19)*smooth((ax-.18)/.14)*smooth((.09-front)/.14)
        crest=smooth((height-1.035)/.075)*smooth((.123-ax)/.05)*smooth((front-.10)/.1)
        shell=np.maximum(crest,smooth((b*.9-g+.027)/.043)*smooth((r-.18)/.14)*.95)
    else:
        ax=np.abs(x+.025)
        shoulder=smooth((ax-.28)/.10)*smooth((height-1.07)/.15)
        bracer=smooth((ax-.58)/.14)*smooth((height-.68)/.12)*smooth((1.12-height)/.15)
        crest=smooth((height-1.27)/.10)*smooth((.215-ax)/.07)
        shell=np.maximum.reduce([shoulder,bracer,crest,smooth((b-g+.014)/.067)])
    available=(1-ivory)*(1-heat)
    membrane=membrane*available
    shell=shell*available*(1-membrane)
    flesh = np.clip((r - np.maximum(.66*b, .88*g) - .009) / .071, 0, 1)
    flesh *= available*(1-shell)*(1-membrane)
    flesh = np.clip(gaussian_filter(flesh,.7),0,1)
    hot = gaussian_filter(np.clip(heat*1.55,0,1),.40)
    weights = [flesh, hot, shell]
    if imp:
        weights.append(membrane)
    mask = np.stack([flesh,hot,shell,membrane],-1)
    write(mask*255, "region_mask")
    aliases = [family+"_a", family+"_b", family+"_c",
               "hh_crucible_mother" if "cinderling" in family else "hh_high_pyre"]
    shadow = [np.array(c)/255 for c in ([0,0,0],[27,11,19],[18,17,22],[24,18,21])]
    light = [np.array(c)/255 for c in ([255,255,255],[124,58,61],[88,80,82],[102,85,79])]
    glow_low = [None,[.59,.18,.025],[.55,.37,.14],[.58,.42,.19]]
    glow_hi = [None,[1,.91,.44],[1,.96,.78],[1,.98,.88]]
    report = {}
    variants = {}
    for i, name in enumerate(aliases):
        ramps = []
        for channel, weight in enumerate(weights):
            use = weight * covered
            if not np.any(use > .80):
                raise ValueError(f"{name} has no full-weight texels in channel {channel}")
            if i:
                lum = np.sum(rgb*np.array([.2126,.7152,.0722]),axis=-1)
                lo, hi = np.percentile(lum[use>.80], [1,99])
                level = np.clip((lum-lo) / max(.04,hi-lo),0,1)
                if channel==1:
                    dark,bright=np.array(glow_low[i]),np.array(glow_hi[i])
                elif channel==2:
                    dark,bright=shadow[i]*.64,light[i]*.70
                elif channel==3:
                    dark,bright=shadow[i]*.76,light[i]*.88
                else:
                    dark,bright=shadow[i],light[i]
                target = dark + (bright-dark)*level[...,None]**.85
            else:
                target = rgb
            fitted, error = fit_ramps(rgb, {name:target}, use, core_threshold=.80)
            ramp = fitted[name]
            ramps.append(ramp)
            report[f"{name}/{channel}"]=error
        variants[name]=ramps
    cfg={"variants": aliases,"materials":[{"base":"Body","prefix":"HesperBody","mask":"body_region_mask.png","ramps":variants}]}
    (tex / "body_ramps.json").write_text(json.dumps(cfg,indent=1)+"\n")
    print("Tier fit",report)
