"""Group skinned triangles by anatomy for the Cerberus motion fit and its independent clearance check."""

HEAD_BONES = {'Head', 'Jaw', 'MawGlow', 'Socket_Bite'}


def bone_region(name):
    if name.startswith('Neck1'):
        return 'neck'
    if name in HEAD_BONES:
        return 'C'
    if name.endswith(('_L', '_R')) and name[:-2] in HEAD_BONES:
        return name[-1]
    return 'body'


def face_region(bones, extra_neck):
    labels = [bone_region(bone) for bone in bones]
    region = max(labels, key=labels.count)
    # The shoulder end of the added neck is weighted to Spine3 to keep the open seam inside the chest.
    return 'neck' if extra_neck and region == 'body' else region
