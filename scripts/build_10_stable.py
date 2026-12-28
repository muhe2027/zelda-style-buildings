#!/usr/bin/env python3
"""Build 10_Stable.glb + preview PNG. Pure stdlib + Pillow, no Blender needed.

Stylized medieval stable matching the kit palette (plaster walls, red
gabled roof, open stalls, hay loft, fences and hay bales).
Geometry is generated from primitives (box / prism / cylinder / cone /
sphere) with flat-shaded normals; materials use baseColorFactor so the
GLB is self-contained and loads in any glTF viewer / mini-game engine.
"""
import json, math, struct, os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..")
GLB_PATH = os.path.join(OUT_DIR, "glb", "10_Stable.glb")
PNG_PATH = os.path.join(OUT_DIR, "previews", "10_Stable.png")

MATERIALS = {  # name: (baseColor rgb, roughness, emissive rgb, emissive strength)
    "Plaster":    ((0.96, 0.90, 0.76), 0.9,  None, 0),
    "PlasterWhite": ((1.00, 0.96, 0.84), 0.9, None, 0),
    "Wood":       ((0.60, 0.40, 0.23), 0.85, None, 0),
    "WoodDark":   ((0.41, 0.26, 0.15), 0.85, None, 0),
    "Stone":      ((0.66, 0.64, 0.59), 0.95, None, 0),
    "RoofOrange": ((0.89, 0.52, 0.24), 0.85, None, 0),
    "RoofRed":    ((0.78, 0.33, 0.23), 0.85, None, 0),
    "AwningTeal": ((0.19, 0.63, 0.59), 0.9,  None, 0),
    "AwningCream": ((0.98, 0.94, 0.82), 0.9, None, 0),
    "WarmGlass":  ((1.00, 0.72, 0.32), 0.3,  (1.0, 0.55, 0.18), 0.7),
    "Gold":       ((0.95, 0.72, 0.22), 0.35, None, 0),
    "Iron":       ((0.22, 0.24, 0.28), 0.5,  None, 0),
    "Bread":      ((0.85, 0.60, 0.32), 0.8,  None, 0),
    "Leaf":       ((0.25, 0.65, 0.30), 0.9,  None, 0),
    "FlowerPink": ((0.95, 0.45, 0.65), 0.9,  None, 0),
    "FlowerYellow": ((0.98, 0.80, 0.25), 0.9, None, 0),
    "Smoke":      ((0.92, 0.94, 0.96), 1.0,  None, 0),
    "Hay": ((0.92, 0.78, 0.38), 0.95, None, 0),
    "Water": ((0.25, 0.55, 0.85), 0.25, None, 0),
    "Fire":       ((1.00, 0.45, 0.12), 0.6,  (1.0, 0.3, 0.05), 1.6),
}

PARTS = []  # (name, material, verts[(x,y,z)], faces[(i,j,k,...)])

def _add(name, mat, verts, faces):
    PARTS.append((name, mat, verts, faces))

def box(name, mat, c, d, rz=0.0, rx=0.0, ry=0.0):
    x, y, z = c; hx, hy, hz = d[0]/2, d[1]/2, d[2]/2
    raw = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
           (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    def rot(p):
        px, py, pz = p
        if rx:
            py, pz = py*math.cos(rx)-pz*math.sin(rx), py*math.sin(rx)+pz*math.cos(rx)
        if ry:
            px, pz = px*math.cos(ry)+pz*math.sin(ry), -px*math.sin(ry)+pz*math.cos(ry)
        if rz:
            px, py = px*math.cos(rz)-py*math.sin(rz), px*math.sin(rz)+py*math.cos(rz)
        return (px+x, py+y, pz+z)
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]
    _add(name, mat, [rot(p) for p in raw], faces)

def prism(name, mat, c, w, d, h):
    """Gabled roof: ridge along Y, base centre at c."""
    x, y, z = c; hw, hd = w/2, d/2
    v = [(x-hw,y-hd,z),(x+hw,y-hd,z),(x+hw,y+hd,z),(x-hw,y+hd,z),
         (x,y-hd,z+h),(x,y+hd,z+h)]
    faces = [(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4),(0,3,2,1)]
    _add(name, mat, v, faces)

def cylinder(name, mat, c, r, h, seg=14, r_top=None, axis="z"):
    x, y, z = c; rt = r if r_top is None else r_top
    verts, faces = [], []
    for i in range(seg):
        a = 2*math.pi*i/seg
        verts.append((x+r*math.cos(a), y+r*math.sin(a), z-h/2))
    for i in range(seg):
        a = 2*math.pi*i/seg
        verts.append((x+rt*math.cos(a), y+rt*math.sin(a), z+h/2))
    for i in range(seg):
        j = (i+1) % seg
        faces.append((i, j, seg+j, seg+i))
    faces.append(tuple(range(seg-1, -1, -1)))          # bottom cap
    faces.append(tuple(range(seg, 2*seg)))             # top cap
    if axis == "y":  # rotate z-axis onto y (front-facing discs)
        verts = [(vx, y+(vz-z), z+(vy-y)) for vx, vy, vz in verts]
    _add(name, mat, verts, faces)

def cone(name, mat, c, r, h, seg=16):
    cylinder(name, mat, c, r, h, seg=seg, r_top=0.001)

def sphere(name, mat, c, s, seg=12, rings=8):
    x, y, z = c; verts, faces = [], []
    for ri in range(rings+1):
        phi = math.pi*ri/rings
        for si in range(seg):
            th = 2*math.pi*si/seg
            verts.append((x+s[0]*math.sin(phi)*math.cos(th),
                          y+s[1]*math.sin(phi)*math.sin(th),
                          z+s[2]*math.cos(phi)))
    for ri in range(rings):
        for si in range(seg):
            a = ri*seg+si; b = ri*seg+(si+1) % seg
            faces.append((a, b, b+seg, a+seg))
    _add(name, mat, verts, faces)

def window(x, y, z, w=0.55, h=0.7):
    box("WinFrame", "WoodDark", (x, y, z), (w+0.14, 0.10, h+0.14))
    box("WinGlass", "WarmGlass", (x, y-0.04, z), (w, 0.06, h))
    box("WinBarV", "WoodDark", (x, y-0.08, z), (0.05, 0.04, h))
    box("WinBarH", "WoodDark", (x, y-0.08, z), (w, 0.04, 0.05))
    box("FlowerBox", "Wood", (x, y-0.16, z-h/2-0.12), (w+0.2, 0.22, 0.18))
    for i, m in enumerate(["FlowerPink", "FlowerYellow", "FlowerPink"]):
        sphere("Flower", m, (x-w/3+i*w/3, y-0.18, z-h/2+0.02), (0.11,)*3, seg=8, rings=6)

def barrel(x, y):
    cylinder("Barrel", "Wood", (x, y, 0.35), 0.30, 0.7, seg=12)
    cylinder("BarrelBand", "Iron", (x, y, 0.55), 0.315, 0.07, seg=12)

def crate(x, y, s=0.55, rz=0.0):
    box("Crate", "Wood", (x, y, s/2), (s, s, s), rz=rz)

# ---------------------------------------------------------------- stable
# main barn block (back wall + side walls), open front with three stalls
box("StoneBase", "Stone", (0, 0, 0.12), (5.6, 3.8, 0.24))
box("BackWall", "Plaster", (0, 1.55, 1.55), (5.2, 0.3, 2.9))
for sx in (-1, 1):
    box("SideWall", "Plaster", (sx*2.45, 0, 1.55), (0.3, 3.4, 2.9))
    box("CornerPost", "WoodDark", (sx*2.45, -1.65, 1.55), (0.34, 0.34, 2.9))
box("LoftBlock", "PlasterWhite", (0, 0, 3.72), (5.2, 3.4, 1.28))
prism("Roof", "RoofRed", (0, 0, 4.36), 5.9, 4.1, 1.45)
box("RidgeBeam", "WoodDark", (0, 0, 5.83), (0.18, 4.2, 0.16))
# stall dividers + half doors (Dutch doors) across the open front
for i, x in enumerate((-1.65, 0.0, 1.65)):
    box("StallDoor", "Wood", (x, -1.68, 0.78), (1.35, 0.12, 1.15))
    box("StallDoorBrace", "WoodDark", (x, -1.76, 0.78), (1.5, 0.06, 0.16), ry=math.radians(38))
    box("StallDoorBrace2", "WoodDark", (x, -1.76, 0.78), (1.5, 0.06, 0.16), ry=math.radians(-38))
    sphere("StallKnob", "Iron", (x+0.5, -1.78, 1.05), (0.06,)*3, seg=8, rings=6)
    # hay pile visible over each half door
    sphere("StallHay", "Hay", (x-0.25, -1.25, 1.28), (0.45, 0.35, 0.28), seg=10, rings=7)
for x in (-0.83, 0.83):
    box("StallPost", "WoodDark", (x, -1.65, 1.55), (0.26, 0.3, 2.9))
box("FrontBeam", "WoodDark", (0, -1.65, 2.92), (5.2, 0.3, 0.3))
# hay-loft hatch with hay spilling out + pulley beam
box("LoftHatch", "WoodDark", (0, -1.73, 3.82), (1.15, 0.1, 1.05))
box("LoftHatchBrace", "Wood", (0, -1.80, 3.82), (1.3, 0.05, 0.15), ry=math.radians(42))
box("PulleyBeam", "WoodDark", (0, -2.05, 4.5), (0.16, 1.3, 0.16))
cylinder("PulleyWheel", "Iron", (0, -2.62, 4.38), 0.16, 0.08, seg=14, axis="y")
box("Rope", "WoodDark", (0, -2.62, 3.95), (0.045, 0.045, 0.8))
cylinder("HayBaleHoist", "Hay", (0, -2.62, 3.3), 0.34, 0.6, seg=14, axis="y")
# loft windows either side of the hatch
window(-1.8, -1.73, 3.85, w=0.55, h=0.65)
window(1.8, -1.73, 3.85, w=0.55, h=0.65)
# horseshoe sign on a bracket
box("SignPost", "WoodDark", (2.95, -1.9, 1.35), (0.14, 0.14, 2.7))
box("SignBracket", "WoodDark", (2.95, -2.25, 2.55), (0.09, 0.85, 0.09))
cylinder("SignBoard", "Wood", (2.95, -2.6, 2.05), 0.44, 0.07, seg=18, axis="y")
for i in range(9):  # horseshoe made of small iron studs in a U
    a = math.radians(200 - i*27.5)
    sphere("HorseshoeStud", "Iron",
           (2.95+0.24*math.cos(a), -2.66, 2.08+0.24*math.sin(a)), (0.055,)*3, seg=8, rings=6)
# paddock fences in front (two rails + posts), gap in the middle
for side in (-1, 1):
    for i in range(4):
        x = side*(1.1 + i*0.95)
        box("FencePost", "WoodDark", (x, -3.1, 0.5), (0.14, 0.14, 1.0))
    for z in (0.42, 0.82):
        box("FenceRail", "Wood", (side*2.52, -3.1, z), (3.0, 0.08, 0.14))
# water trough, hay bales, barrels, crates, lantern
box("Trough", "WoodDark", (-2.6, -2.35, 0.28), (1.5, 0.55, 0.5))
box("TroughWater", "Water", (-2.6, -2.35, 0.5), (1.34, 0.42, 0.08))
for (x, y, rz) in ((2.7, -2.5, 0.3), (2.15, -2.95, -0.2)):
    cylinder("HayBale", "Hay", (x, y, 0.42), 0.42, 0.75, seg=14, axis="y")
barrel(-3.15, -1.5); barrel(3.2, -0.9)
crate(-3.2, -0.7, 0.55, 0.2); crate(3.15, -1.75, 0.5, -0.25)
box("LanternPost", "WoodDark", (-1.15, -3.05, 0.95), (0.11, 0.11, 1.9))
box("Lantern", "Iron", (-1.15, -3.05, 1.98), (0.26, 0.26, 0.34))
box("LanternGlow", "WarmGlass", (-1.15, -3.05, 1.98), (0.18, 0.18, 0.24))
cone("LanternCap", "RoofRed", (-1.15, -3.05, 2.28), 0.26, 0.24, seg=10)
sphere("Bush", "Leaf", (3.05, 0.9, 0.34), (0.42, 0.38, 0.34), seg=10, rings=7)
sphere("BushFlower", "FlowerPink", (2.85, 0.6, 0.52), (0.1,)*3, seg=8, rings=6)
sphere("Bush2", "Leaf", (-3.05, 1.1, 0.3), (0.36, 0.32, 0.3), seg=10, rings=7)

# ---------------------------------------------------------------- GLB out
def flat_mesh(verts, faces):
    """Expand to flat-shaded triangles; returns positions, normals, indices."""
    pos, nor, idx = [], [], []
    for f in faces:
        tris = [(f[0], f[i], f[i+1]) for i in range(1, len(f)-1)]
        for t in tris:
            a, b, c = (verts[i] for i in t)
            ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
            vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
            nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
            ln = math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
            n = (nx/ln, ny/ln, nz/ln)
            base = len(pos)//3
            for p in (a, b, c):
                pos.extend(p); nor.extend(n)
            idx.extend((base, base+1, base+2))
    return pos, nor, idx

def build_glb(path):
    mat_names = list(MATERIALS)
    gltf = {"asset": {"version": "2.0", "generator": "zelda-style-buildings build_10_stable.py"},
            "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "10_Stable", "children": []}],
            "meshes": [], "materials": [], "accessors": [], "bufferViews": []}
    for name in mat_names:
        col, rough, emit, estr = MATERIALS[name]
        m = {"name": name, "pbrMetallicRoughness": {
            "baseColorFactor": [*col, 1.0], "roughnessFactor": rough,
            "metallicFactor": 0.05 if name in ("Gold", "Iron") else 0.0}}
        if emit:
            m["emissiveFactor"] = [min(1.0, e*estr) for e in emit]
        gltf["materials"].append(m)
    blob = bytearray()
    def add_view(data, target):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob); blob.extend(data)
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": off,
                                    "byteLength": len(data), "target": target})
        return len(gltf["bufferViews"]) - 1
    total_tris = 0
    for name, mat, verts, faces in PARTS:
        pos, nor, idx = flat_mesh(verts, faces)
        total_tris += len(idx)//3
        pview = add_view(struct.pack("<%df" % len(pos), *pos), 34962)
        nview = add_view(struct.pack("<%df" % len(nor), *nor), 34962)
        iview = add_view(struct.pack("<%dI" % len(idx), *idx), 34963)
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        gltf["accessors"].append({"bufferView": pview, "componentType": 5126,
            "count": len(pos)//3, "type": "VEC3",
            "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
        gltf["accessors"].append({"bufferView": nview, "componentType": 5126,
            "count": len(nor)//3, "type": "VEC3"})
        gltf["accessors"].append({"bufferView": iview, "componentType": 5125,
            "count": len(idx), "type": "SCALAR"})
        a = len(gltf["accessors"]) - 3
        gltf["meshes"].append({"name": name, "primitives": [{
            "attributes": {"POSITION": a, "NORMAL": a+1}, "indices": a+2,
            "material": mat_names.index(mat)}]})
        gltf["nodes"].append({"name": name, "mesh": len(gltf["meshes"])-1})
        gltf["nodes"][0]["children"].append(len(gltf["nodes"])-1)
    gltf["buffers"] = [{"byteLength": len(blob)}]
    js = json.dumps(gltf).encode()
    while len(js) % 4:
        js += b" "
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
    return total_tris, total

# ---------------------------------------------------------------- preview
def render_preview(path, W=960, H=720):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H))
    px = img.load()
    for yy in range(H):  # sky gradient
        t = yy / H
        col = (int(120+90*t), int(190+45*t), int(240+10*t))
        for xx in range(W):
            px[xx, yy] = col
    dr = ImageDraw.Draw(img)
    az, el = math.radians(-32), math.radians(24)
    def proj(p):
        x, y, z = p
        x, y = x*math.cos(az)-y*math.sin(az), x*math.sin(az)+y*math.cos(az)
        return (x, y*math.sin(el)+z*math.cos(el), y*math.cos(el)-z*math.sin(el))
    scale, cx, cy = 78, W/2, H*0.78
    # grass ground disc
    ground = [proj((4.6*math.cos(a), 4.6*math.sin(a), 0)) for a in
              [2*math.pi*i/40 for i in range(40)]]
    dr.polygon([(cx+p[0]*scale, cy-p[1]*scale) for p in ground], fill=(105, 190, 82))
    light = (-0.45, -0.55, 0.71)
    import numpy as np
    canvas = np.asarray(img).astype(np.float64)
    zbuf = np.full((H, W), 1e18)
    for name, mat, verts, faces in PARTS:
        base = MATERIALS[mat][0]
        for f in faces:
            for ti in range(1, len(f)-1):
                pts = [verts[f[0]], verts[f[ti]], verts[f[ti+1]]]
                a, b, c = pts
                ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
                vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
                nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
                ln = math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
                diff = max(0.0, (nx*light[0]+ny*light[1]+nz*light[2])/ln)
                shade = 0.68 + 0.42*diff
                col = np.array([min(255, 255*v*shade) for v in base])
                pp = [proj(p) for p in pts]
                sx = np.array([cx+p[0]*scale for p in pp])
                sy = np.array([cy-p[1]*scale for p in pp])
                sd = np.array([p[2] for p in pp])  # smaller = nearer
                x0, x1 = max(0, int(sx.min())), min(W-1, int(sx.max())+1)
                y0, y1 = max(0, int(sy.min())), min(H-1, int(sy.max())+1)
                if x1 < x0 or y1 < y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1))
                den = (sy[1]-sy[2])*(sx[0]-sx[2]) + (sx[2]-sx[1])*(sy[0]-sy[2])
                if abs(den) < 1e-9:
                    continue
                w0 = ((sy[1]-sy[2])*(gx-sx[2]) + (sx[2]-sx[1])*(gy-sy[2]))/den
                w1 = ((sy[2]-sy[0])*(gx-sx[2]) + (sx[0]-sx[2])*(gy-sy[2]))/den
                w2 = 1-w0-w1
                depth = w0*sd[0] + w1*sd[1] + w2*sd[2]
                mask = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001) & \
                       (depth < zbuf[y0:y1+1, x0:x1+1])
                if mask.any():
                    zbuf[y0:y1+1, x0:x1+1][mask] = depth[mask]
                    canvas[y0:y1+1, x0:x1+1][mask] = col
    Image.fromarray(canvas.astype("uint8")).save(path)

if __name__ == "__main__":
    os.makedirs(os.path.dirname(GLB_PATH), exist_ok=True)
    os.makedirs(os.path.dirname(PNG_PATH), exist_ok=True)
    tris, size = build_glb(GLB_PATH)
    render_preview(PNG_PATH)
    print(f"parts={len(PARTS)} tris={tris} glb_bytes={size}")
    print(GLB_PATH); print(PNG_PATH)
