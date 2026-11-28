"""Locate the four hanging claws by mesh connectivity and fit a centreline down each digit.

The Pyre-Gog's palms are about twice the width of the goblin's. A level cut 16-20 cm
below each wrist crosses four separated digit shells in the photographed rest pose.
The thumb is the medial claw. The three outer claws run from the front to the back.
"""
from pathlib import Path
import heapq
import json
import sys

import bpy
import numpy as np

project = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
body = bpy.data.objects["Body"]
coords = np.array([tuple(body.matrix_world @ v.co) for v in body.data.vertices])
piece = np.zeros(len(coords), np.int32)
body.data.attributes["piece"].data.foreach_get("value",piece)
adj = [[] for vertex in coords]
for edge in body.data.edges:
    i,j=edge.vertices
    distance = float(np.linalg.norm(coords[i] - coords[j]))
    adj[i].append((j,distance))
    adj[j].append((i,distance))
joints = json.loads((project/"work/joints_final.json").read_text())["joints"]


def component(start, domain):
    seen = {start}
    todo = [start]
    while todo:
        current = todo.pop()
        for neighbor, length in adj[current]:
            if neighbor in domain and neighbor not in seen:
                seen.add(neighbor)
                todo.append(neighbor)
    return seen


def distances(start, selected):
    distance = {start:0.}
    queue = [(0.,start)]
    while queue:
        d,i = heapq.heappop(queue)
        if d > distance[i]:
            continue
        for j,cost in adj[i]:
            if j in selected and d+cost < distance.get(j,float("inf")):
                distance[j]=d+cost
                heapq.heappush(queue,(d+cost,j))
    return distance


fit = {}
for side in ("R","L"):
    wrist = np.array(joints[f"{side}_Hand"])
    forearm = np.array(joints[f"{side}_Forearm"])
    direction = wrist-forearm
    direction /= np.linalg.norm(direction)
    domain = set(np.flatnonzero((piece == 0) & (np.linalg.norm(coords-wrist,axis=1)<.52)
                                & (((coords-wrist)@direction)>-.11)).tolist())
    wrist_index = min(domain,key=lambda i:np.linalg.norm(coords[i]-wrist))
    hand = component(wrist_index,domain)
    separated = None
    for cut in np.arange(.12,.23,.0025):
        remaining = {i for i in hand if coords[i,2] < wrist[2]-cut}
        claws = []
        while remaining:
            group = component(next(iter(remaining)),remaining)
            remaining.difference_update(group)
            if len(group)>=12:
                claws.append(group)
        if len(claws)==4:
            separated = claws
            break
    if separated is None:
        raise ValueError(f"{side} hand did not separate into four claws")
    tip = {min(group,key=lambda i:coords[i,2]):group for group in separated}
    thumb = min(tip,key=lambda i:abs(coords[i,0]))
    tips = [thumb]+sorted(set(tip)-{thumb},key=lambda i:coords[i,1])
    labels = np.array(sorted(hand))
    dists = [distances(i,hand) for i in tips]
    ds=np.array([[d[int(i)] for i in labels] for d in dists])
    owner=np.argmin(ds,axis=0)
    result={"verts":{}}
    for k,(name,i) in enumerate(zip(["thumb","index","middle","ring"],tips)):
        ids = labels[owner==k]
        root_z=wrist[2]-(.040 if k==0 else .105)
        levels=np.linspace(root_z,coords[i,2],13)
        points=[]
        for z in levels[:-1]:
            # Use the nearby surface ring of this finger as opposed to one outside edge.
            nearest=ids[np.argsort(np.abs(coords[ids,2]-z))[:8]]
            pt=coords[nearest].mean(0);pt[2]=z
            points.append(pt.tolist())
        points.append(coords[i].tolist())
        result[name]=points
        result["verts"][name]=sorted(tip[i])
        print("CLAW",side,name,"tip",np.round(coords[i],3),"knuckle",np.round(points[0],3),"vertices",len(tip[i]))
    fit[side]=result
(project/"work/fingers_fit.json").write_text(json.dumps(fit,indent=1)+"\n")
