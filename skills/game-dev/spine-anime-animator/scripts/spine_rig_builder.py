import sys
import os
import json
import math
import subprocess
import numpy as np
from PIL import Image

SPINE_COM = os.environ.get("SPINE_COM", r"D:\3DApps\Spine Pro v3.8.75 (WIN)\Setup\Spine.com")      # set SPINE_COM to the full path of your own Spine.com

class SpineRigBuilder:
    """
    Spine Pro 3.8.75 Rig and Skeleton Builder.
    Supports:
    - Hierarchical bone trees with exact forward and inverse kinematics setup transforms.
    - Transform constraints (e.g. 2.5D head parallax, dual-eye gaze tracking).
    - Slot attachments (region, weighted mesh with perimeter hull ordering, and clipping masks).
    - Spine 3.8 array-based skins export.
    """
    def __init__(self, width=1086, height=1448):
        self.width = width
        self.height = height
        self.bones = []
        self.bone_map = {}
        self.bone_index = {}
        self.slots = []
        self.transform_constraints = []
        self.ik_constraints = []
        self.attachments = {}
        self.animations = {}

    def add_bone(self, name, parent=None, x=0.0, y=0.0, rotation=0.0, length=0.0, color=None):
        idx = len(self.bones)
        b = {"name": name}
        if parent is not None:
            b["parent"] = parent
        if round(length, 2) != 0:
            b["length"] = round(length, 2)
        if round(rotation, 2) != 0:
            b["rotation"] = round(rotation, 2)
        if round(x, 2) != 0:
            b["x"] = round(x, 2)
        if round(y, 2) != 0:
            b["y"] = round(y, 2)
        if color:
            b["color"] = color

        # Compute exact world position and rotation
        if parent is None:
            wx, wy, wrot = x, y, rotation
        else:
            p = self.bone_map[parent]
            prad = math.radians(p["wrot"])
            wx = p["wx"] + x * math.cos(prad) - y * math.sin(prad)
            wy = p["wy"] + x * math.sin(prad) + y * math.cos(prad)
            wrot = p["wrot"] + rotation

        self.bones.append(b)
        self.bone_map[name] = {"data": b, "wx": wx, "wy": wy, "wrot": wrot, "index": idx}
        self.bone_index[name] = idx
        return idx

    def add_bone_world(self, name, parent, wx, wy, wrot=0.0, length=0.0, color=None):
        p = self.bone_map[parent]
        dx = wx - p["wx"]
        dy = wy - p["wy"]
        prad = math.radians(p["wrot"])
        lx = dx * math.cos(prad) + dy * math.sin(prad)
        ly = -dx * math.sin(prad) + dy * math.cos(prad)
        lrot = wrot - p["wrot"]
        return self.add_bone(name, parent, lx, ly, lrot, length, color)

    def world_to_local(self, bone_name, wx, wy, wrot=0.0):
        b = self.bone_map[bone_name]
        dx = wx - b["wx"]
        dy = wy - b["wy"]
        rad = math.radians(b["wrot"])
        lx = dx * math.cos(rad) + dy * math.sin(rad)
        ly = -dx * math.sin(rad) + dy * math.cos(rad)
        lrot = wrot - b["wrot"]
        return round(lx, 2), round(ly, 2), round(lrot, 2)

    def add_slot(self, name, bone, attachment=None, blend=None, color=None):
        s = {"name": name, "bone": bone}
        if attachment is not None:
            s["attachment"] = attachment
        if color is not None:
            s["color"] = color
        if blend is not None:
            s["blend"] = blend
        self.slots.append(s)

    def add_region_attachment(self, slot, att_name, bone_name, wx, wy, width, height, path=None, scaleX=1.0, scaleY=1.0):
        lx, ly, lrot = self.world_to_local(bone_name, wx, wy, 0.0)
        att = {"width": width, "height": height}
        if path and path != att_name:
            att["path"] = path
        if lx != 0:
            att["x"] = lx
        if ly != 0:
            att["y"] = ly
        if lrot != 0:
            att["rotation"] = lrot
        if scaleX != 1.0:
            att["scaleX"] = scaleX
        if scaleY != 1.0:
            att["scaleY"] = scaleY
        self.attachments.setdefault(slot, {})[att_name] = att

    def add_clipping_attachment(self, slot, att_name, bone_name, end_slot, polygon_world_pts, color="ce3a3aff"):
        """
        Adds a Spine 3.8 clipping attachment to `slot`.
        `end_slot`: Name of the slot where clipping stops.
        `polygon_world_pts`: List of (wx, wy) coordinates in Spine world space.
        """
        local_verts = []
        for wx, wy in polygon_world_pts:
            lx, ly, _ = self.world_to_local(bone_name, wx, wy, 0.0)
            local_verts.extend([lx, ly])

        att = {
            "type": "clipping",
            "end": end_slot,
            "vertexCount": len(polygon_world_pts),
            "vertices": local_verts,
            "color": color
        }
        self.attachments.setdefault(slot, {})[att_name] = att
        return att

    def add_transform_constraint(self, name, bones, target, translateMix=1.0, rotateMix=0.0, scaleMix=0.0, shearMix=0.0, local=False, relative=False, order=None):
        tc = {
            "name": name,
            "order": order if order is not None else len(self.transform_constraints),
            "bones": bones if isinstance(bones, list) else [bones],
            "target": target,
            "translateMix": translateMix,
            "rotateMix": rotateMix,
            "scaleMix": scaleMix,
            "shearMix": shearMix
        }
        if local:
            tc["local"] = True
        if relative:
            tc["relative"] = True
        self.transform_constraints.append(tc)
        return tc

    def add_grid_mesh_attachment(self, slot, att_name, wx_center, wy_center, width, height, cols, rows, weight_fn):
        """
        Builds a Spine 3.8 weighted mesh attachment with (cols+1) x (rows+1) vertices.
        Spine requires the first `hull` vertices in `uvs` and `vertices` to be the
        outer perimeter vertices in order, followed by interior vertices.
        """
        perim_coords = []
        for c in range(cols + 1):
            perim_coords.append((c, 0))
        for r in range(1, rows + 1):
            perim_coords.append((cols, r))
        for c in range(cols - 1, -1, -1):
            perim_coords.append((c, rows))
        for r in range(rows - 1, 0, -1):
            perim_coords.append((0, r))

        interior_coords = []
        for r in range(1, rows):
            for c in range(1, cols):
                interior_coords.append((c, r))

        all_coords = perim_coords + interior_coords
        coord_to_idx = {pt: i for i, pt in enumerate(all_coords)}
        hull_count = len(perim_coords)

        uvs = []
        vertices = []
        x_left = wx_center - width / 2.0
        y_top = wy_center + height / 2.0

        for (c, r) in all_coords:
            u = round(c / float(cols), 5)
            v = round(r / float(rows), 5)
            uvs.extend([u, v])
            wx = x_left + u * width
            wy = y_top - v * height

            bw = [(bname, w) for (bname, w) in weight_fn(u, v, wx, wy) if w > 0.0001]
            total_w = sum(w for _, w in bw)
            bw = [(bname, w / total_w) for bname, w in bw]

            vertices.append(len(bw))
            for bname, w in bw:
                b_idx = self.bone_index[bname]
                lx, ly, _ = self.world_to_local(bname, wx, wy, 0.0)
                vertices.extend([b_idx, lx, ly, round(w, 5)])

        triangles = []
        for r in range(rows):
            for c in range(cols):
                i00 = coord_to_idx[(c, r)]
                i10 = coord_to_idx[(c + 1, r)]
                i01 = coord_to_idx[(c, r + 1)]
                i11 = coord_to_idx[(c + 1, r + 1)]
                triangles.extend([i01, i11, i00, i11, i10, i00])

        edges = []
        for i in range(hull_count):
            j = (i + 1) % hull_count
            edges.extend([i * 2, j * 2])

        self.attachments.setdefault(slot, {})[att_name] = {
            "type": "mesh",
            "uvs": uvs,
            "triangles": triangles,
            "vertices": vertices,
            "hull": hull_count,
            "edges": edges,
            "width": width,
            "height": height
        }

    def build_json(self, skeleton_meta=None, animations=None):
        meta = {
            "spine": "3.8.75",
            "x": -self.width / 2.0,
            "y": -self.height / 2.0,
            "width": self.width,
            "height": self.height,
            "fps": 30,
            "images": "./images/",
            "audio": ""
        }
        if skeleton_meta:
            meta.update(skeleton_meta)

        return {
            "skeleton": meta,
            "bones": self.bones,
            "slots": self.slots,
            "transform": self.transform_constraints,
            "skins": [
                {
                    "name": "default",
                    "attachments": self.attachments
                }
            ],
            "animations": animations or {}
        }

    def export_spine_project(self, output_json_path, output_spine_path=None, skeleton_name=None, animations=None):
        os.makedirs(os.path.dirname(os.path.abspath(output_json_path)), exist_ok=True)
        data = self.build_json(animations=animations)
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        if output_spine_path:
            os.makedirs(os.path.dirname(os.path.abspath(output_spine_path)), exist_ok=True)
            if os.path.exists(output_spine_path):
                os.remove(output_spine_path)
            s_name = skeleton_name or os.path.splitext(os.path.basename(output_spine_path))[0]
            cmd = [SPINE_COM, "-i", output_json_path, "-o", output_spine_path, "-r", s_name]
            subprocess.run(cmd, check=True)

        return output_json_path
