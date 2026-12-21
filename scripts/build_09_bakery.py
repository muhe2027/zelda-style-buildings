#!/usr/bin/env python3
"""Build 09_Bakery.glb + preview PNG. Pure stdlib + Pillow, no Blender needed.

Stylized medieval bakery matching the kit palette (plaster walls, orange
gabled roof, teal awning, warm glowing windows, bread sign).
Geometry is generated from primitives (box / prism / cylinder / cone /
sphere) with flat-shaded normals; materials use baseColorFactor so the
GLB is self-contained and loads in any glTF viewer / mini-game engine.
"""
import json, math, struct, os

OUT_DIR = os.path.join(os.path.dirname(__file__), "..")
GLB_PATH = os.path.join(OUT_DIR, "glb", "09_Bakery.glb")
PNG_PATH = os.path.join(OUT_DIR, "previews", "09_Bakery.png")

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
    "Fire":       ((1.00, 0.45, 0.12), 0.6,  (1.0, 0.3, 0.05), 1.6),
}

PARTS = []  # (name, material, verts[(x,y,z)], faces[(i,j,k,...)])

def _add(name, mat, verts, faces):
    PARTS.append((name, mat, verts, faces))

def box(name, mat, c, d, rz=0.0, rx=0.0):
    x, y, z = c; hx, hy, hz = d[0]/2, d[1]/2, d[2]/2
    raw = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),
           (-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
    def rot(p):
        px, py, pz = p
        if rx:
            py, pz = py*math.cos(rx)-pz*math.sin(rx), py*math.sin(rx)+pz*math.cos(rx)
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

# ---------------------------------------------------------------- bakery
box("StoneBase", "Stone", (0, 0, 0.12), (4.1, 3.5, 0.24))
box("Walls", "Plaster", (0, 0, 1.35), (3.6, 3.0, 2.2))
box("WallsUpper", "PlasterWhite", (0, 0.15, 2.95), (3.3, 2.7, 1.0))
prism("Roof", "RoofOrange", (0, 0.1, 3.45), 4.2, 3.6, 1.5)
box("RidgeBeam", "WoodDark", (0, 0.1, 4.97), (0.16, 3.7, 0.14))
# timber framing on the front (y = -1.5 face)
for sx in (-1, 1):
    box("Beam", "WoodDark", (sx*1.72, -1.53, 1.35), (0.16, 0.10, 2.2))
box("BeamTop", "WoodDark", (0, -1.53, 2.37), (3.6, 0.10, 0.16))
box("BeamMid", "WoodDark", (0, -1.53, 0.32), (3.6, 0.10, 0.16))
# door with arch + step + knob
box("Door", "WoodDark", (-1.05, -1.53, 0.80), (0.85, 0.12, 1.6))
cylinder("DoorArch", "WoodDark", (-1.05, -1.53, 1.60), 0.425, 0.12, seg=14, axis="y")
sphere("Knob", "Gold", (-0.78, -1.63, 0.85), (0.06,)*3, seg=8, rings=6)
box("DoorStep", "Stone", (-1.05, -1.85, 0.09), (1.2, 0.55, 0.18))
# shop window (wide) + upper windows
window(0.75, -1.53, 1.45, w=1.25, h=0.95)
window(-0.85, -1.23, 3.0, w=0.55, h=0.65)
window(0.85, -1.23, 3.0, w=0.55, h=0.65)
# striped awning over the shop window
for i in range(6):
    m = "AwningTeal" if i % 2 == 0 else "AwningCream"
    box("AwningStripe", m, (-0.05+i*0.32, -1.95, 2.22), (0.32, 1.05, 0.07),
        rx=math.radians(24))
# hanging bread sign on a bracket
box("SignBracket", "Iron", (1.95, -1.75, 2.75), (0.07, 0.75, 0.07))
box("SignPost", "WoodDark", (1.95, -1.45, 2.35), (0.09, 0.09, 1.5))
cylinder("SignBoard", "Wood", (1.95, -2.05, 2.30), 0.42, 0.07, seg=18, axis="y")
sphere("SignBread", "Bread", (1.95, -2.12, 2.30), (0.30, 0.07, 0.17), seg=12, rings=8)
# stone oven chimney + smoke puffs
box("Chimney", "Stone", (1.15, 0.75, 4.45), (0.55, 0.55, 1.5))
box("ChimneyCap", "Stone", (1.15, 0.75, 5.24), (0.72, 0.72, 0.12))
sphere("Smoke1", "Smoke", (1.15, 0.75, 5.62), (0.24, 0.24, 0.20), seg=10, rings=7)
sphere("Smoke2", "Smoke", (1.32, 0.82, 5.98), (0.33, 0.33, 0.27), seg=10, rings=7)
sphere("Smoke3", "Smoke", (1.58, 0.92, 6.40), (0.44, 0.44, 0.34), seg=10, rings=7)
# outdoor stone oven beside the door
box("Oven", "Stone", (-2.05, -0.9, 0.55), (0.95, 0.95, 1.1))
sphere("OvenDome", "Stone", (-2.05, -0.9, 1.12), (0.5, 0.5, 0.38), seg=12, rings=8)
box("OvenMouth", "Iron", (-2.05, -1.40, 0.55), (0.5, 0.06, 0.45))
sphere("OvenFire", "Fire", (-2.05, -1.44, 0.48), (0.17, 0.05, 0.13), seg=8, rings=6)
# props: flour sacks, crates, barrel, bread shelf
sphere("FlourSack", "PlasterWhite", (1.85, -1.55, 0.32), (0.34, 0.30, 0.34), seg=10, rings=7)
sphere("FlourSack2", "PlasterWhite", (1.45, -1.75, 0.26), (0.28, 0.25, 0.28), seg=10, rings=7)
crate(-1.85, -1.85, 0.55, 0.15); crate(2.15, -0.75, 0.5, -0.3)
barrel(2.15, -1.55)
box("BreadShelf", "Wood", (0.75, -1.78, 0.72), (1.5, 0.4, 0.08))
for i in range(4):
    sphere("Loaf", "Bread", (0.28+i*0.32, -1.78, 0.85), (0.14, 0.10, 0.09), seg=10, rings=7)
# little bush with flowers by the wall
sphere("Bush", "Leaf", (-1.7, -1.7, 0.32), (0.38, 0.34, 0.32), seg=10, rings=7)
sphere("BushFlower", "FlowerPink", (-1.55, -1.95, 0.48), (0.10,)*3, seg=8, rings=6)
sphere("BushFlower2", "FlowerYellow", (-1.88, -1.92, 0.42), (0.10,)*3, seg=8, rings=6)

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
    gltf = {"asset": {"version": "2.0", "generator": "zelda-style-buildings build_09_bakery.py"},
            "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "09_Bakery", "children": []}],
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
