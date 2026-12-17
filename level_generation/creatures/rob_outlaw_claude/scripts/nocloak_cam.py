"""Orthographic camera of the base master views (work/nocloak/cameras.json, fitted by nocloak_fit.py), in glTF axes.
A camera is: azimuth phi and elevation el (degrees; position direction (cos el sin phi, sin el, cos el cos phi), the
model faces +z), the 3D point at the canvas centre, the pixel size in metres, the canvas (1024 x 1536)."""
import numpy as np
from PIL import Image, ImageDraw

UP = np.array([0.0, 1.0, 0.0])


def frame(phi, el=0.0):
    """camera position direction e, view direction d, image right r, image up u"""
    p, t = np.radians(phi), np.radians(el)
    e = np.array([np.cos(t) * np.sin(p), np.sin(t), np.cos(t) * np.cos(p)])
    d = -e
    r = np.cross(d, UP)
    r /= np.linalg.norm(r)
    return e, d, r, np.cross(r, d)


def project(pts, phi, centre, pix, el=0.0, canvas=(1024, 1536)):
    """image (x right, y down) of points (..., 3)"""
    _, _, r, up = frame(phi, el)
    W, H = canvas
    return W / 2 + ((pts - centre) @ r) / pix, H / 2 - ((pts - centre) @ up) / pix


def raster(tri, phi, centre, pix, el=0.0, canvas=(1024, 1536)):
    """silhouette (bool H x W) of triangles (n, 3, 3)"""
    u, v = project(tri, phi, np.asarray(centre), pix, el, canvas)
    im = Image.new('L', canvas, 0)
    dr = ImageDraw.Draw(im)
    for a, b in zip(u, v):
        dr.polygon(list(zip(a.tolist(), b.tolist())), fill=255)
    return np.asarray(im) >= 128


def raster_cam(tri, cam):
    return raster(tri, cam['phi'], cam['centre'], cam['pixel_m'], cam.get('elevation', 0), tuple(cam['canvas']))
