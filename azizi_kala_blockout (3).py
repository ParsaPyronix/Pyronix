"""Azizi Kala - gray 3D blockout animation (18 s, 9:16, 30 fps).
Blender: Scripting tab > Open this file > Run Script, then Render > Render Animation.
Run it in a new, empty project: it deletes all objects in the open scene.
"""
import math
import bpy

scene = bpy.context.scene
# remove EVERY object, including hidden ones left over from an earlier run
for old in list(bpy.data.objects):
    bpy.data.objects.remove(old, do_unlink=True)
for blocks in (bpy.data.meshes, bpy.data.materials, bpy.data.actions, bpy.data.cameras):
    for block in list(blocks):
        if block.users == 0:
            blocks.remove(block)

FPS, END = 30, 540


# ---------- helpers ----------
def finish(obj, name, color, parent=None, smooth=True, bevel=0.0):
    obj.name = name
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (color, color, color, 1)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 4
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = not bevel or len(poly.vertices) == 4
    if parent:
        obj.parent = parent
    return obj


def ball(name, loc, size, parent=None, color=0.45):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    obj = bpy.context.object
    obj.scale = size
    return finish(obj, name, color, parent)


def cyl(name, loc, r, depth, parent=None, color=0.45, rot=(0, 0, 0), bevel=0.06):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object, name, color, parent, bevel=bevel)


def cone(name, loc, r1, r2, depth, parent=None, color=0.45, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return finish(bpy.context.object, name, color, parent, bevel=0.03)


def box(name, loc, dims, parent=None, color=0.45, rot=(0, 0, 0), bevel=0.1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    obj = bpy.context.object
    obj.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, color, parent, bevel=bevel)


def torus(name, loc, major, minor, parent=None, color=0.35, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=72,
                                     location=loc, rotation=rot)
    return finish(bpy.context.object, name, color, parent)


def group(name, loc=(0, 0, 0)):
    empty = bpy.data.objects.new(name, None)
    scene.collection.objects.link(empty)
    empty.location = loc
    return empty


def key(obj, frame, loc=None, rot=None, scale=None):
    for path, value in (("location", loc), ("rotation_euler", rot), ("scale", scale)):
        if value is not None:
            setattr(obj, path, value)
            obj.keyframe_insert(path, frame=frame)


def show(root, start, end):
    """Render the group only between start and end."""
    for obj in [root, *root.children_recursive]:
        for frame, hidden in ((1, start > 1), (start, False), (end + 1, True)):
            obj.hide_render = obj.hide_viewport = hidden
            obj.keyframe_insert("hide_render", frame=frame)
            obj.keyframe_insert("hide_viewport", frame=frame)


def floating(obj, start, end, base, amp=0.15, phase=0.0, spin=0.0):
    for f in range(start, end + 1, 10):
        t = (f - start) / FPS
        key(obj, f, loc=(base[0], base[1], base[2] + amp * math.sin(2.5 * t + phase)),
            rot=(0, 0, spin * math.sin(1.5 * t + phase)))


def pop(obj, start):
    key(obj, start, scale=(0.01, 0.01, 0.01))
    key(obj, start + 10, scale=(1.15, 1.15, 1.15))
    key(obj, start + 16, scale=(1, 1, 1))


# ---------- podium ----------
cyl("podium_top", (0, 0, -0.2), 2.2, 0.4, color=0.6, bevel=0.12)
torus("podium_rim", (0, 0, -0.38), 2.2, 0.08)
cyl("podium_base", (0, 0, -1.5), 1.85, 2.2, color=0.3)
for i in range(16):
    a = math.tau * i / 16
    ball("stud", (2.27 * math.cos(a), 2.27 * math.sin(a), -0.2), (0.07,) * 3, color=0.7)


# ---------- floating decorations ----------
def make_star(r):
    pts = [(math.sin(math.tau * k / 10) * (r if k % 2 == 0 else r * 0.5),
            math.cos(math.tau * k / 10) * (r if k % 2 == 0 else r * 0.5)) for k in range(10)]
    verts = [(x, -0.06, z) for x, z in pts] + [(x, 0.06, z) for x, z in pts]
    faces = [list(range(10)), list(range(19, 9, -1))]
    faces += [[k, k + 10, (k + 1) % 10 + 10, (k + 1) % 10] for k in range(10)]
    mesh = bpy.data.meshes.new("star")
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new("star", mesh)
    scene.collection.objects.link(obj)
    return finish(obj, "star", 0.5, smooth=False)


for i, loc in enumerate([(-1.9, 1.5, 5.8), (1.9, 1.5, 5.3), (-2.1, 1.5, 2.6), (2.1, 1.5, 2.2)]):
    floating(make_star(0.24), 1, END, loc, 0.12, i, 0.6)
for i, loc in enumerate([(-2.0, 1.5, 4.3), (1.8, 1.5, 3.8), (-1.3, 2.0, 6.4), (1.2, 2.0, 6.1)]):
    floating(ball("bubble", loc, (0.17,) * 3), 1, END, loc, 0.18, i * 1.7)


# ---------- mascot: a cream jar with a lid hat and a bow ----------
def mascot(name, loc):
    root = group(name, loc)
    cyl("jar", (0, 0, 0.6), 0.9, 1.2, root, 0.65, bevel=0.35)
    cyl("lid", (0, 0, 1.36), 0.72, 0.34, root, 0.4, bevel=0.1)
    for side in (-1, 1):
        ball("eye", (0.3 * side, -0.87, 0.72), (0.15, 0.07, 0.18), root, 0.08)
        ball("glint", (0.34 * side, -0.94, 0.79), (0.04,) * 3, root, 0.95)
        ball("cheek", (0.56 * side, -0.73, 0.45), (0.13, 0.05, 0.08), root, 0.3)
        cone("bow", (0.22 * side, -0.2, 1.68), 0.2, 0.03, 0.4, root, 0.25, (0, -side * math.pi / 2, 0))
    ball("knot", (0, -0.2, 1.68), (0.1,) * 3, root, 0.25)
    for k in range(9):  # smile
        a = math.radians(-50 + 12.5 * k)
        ball("smile", (0.24 * math.sin(a), -0.91, 0.55 - 0.16 * math.cos(a)), (0.035,) * 3, root, 0.08)
    return root


# ---------- scene 1: phone and location pin (frames 1-90) ----------
s1 = group("scene1")
phone = group("phone", (0, 0, 0))
phone.parent = s1
box("body", (0, 0, 1.3), (1.4, 0.25, 2.5), phone, 0.3, bevel=0.12)
box("screen", (0, -0.14, 1.3), (1.18, 0.05, 2.15), phone, 0.65, bevel=0.02)
pin = group("pin", (0, -0.45, 5))
pin.parent = s1
# one solid teardrop: a sharp tip plus a round head, as a single mesh
outline = [(0.0, 0.0)] + [(0.6 * math.cos(math.radians(d)), 0.95 + 0.6 * math.sin(math.radians(d)))
                          for d in [320.9 + 258.2 * i / 48 for i in range(49)]]
n = len(outline)
verts = [(x, -0.2, z) for x, z in outline] + [(x, 0.2, z) for x, z in outline]
faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
faces += [[k, k + n, (k + 1) % n + n, (k + 1) % n] for k in range(n)]
mesh = bpy.data.meshes.new("pin_body")
mesh.from_pydata(verts, [], faces)
body = bpy.data.objects.new("pin_body", mesh)
scene.collection.objects.link(body)
finish(body, "pin_body", 0.45, pin, smooth=False, bevel=0.1)
ball("pin_dot", (0, -0.21, 0.95), (0.24, 0.07, 0.24), pin, 0.8)
pop(phone, 5)
# GPS signal rings spread on the screen, then the pin pops out of the phone
for i, start in enumerate((14, 22, 30)):
    ring = torus("ring", (0, -0.2, 1.3), 0.55, 0.035, s1, 0.85, (math.pi / 2, 0, 0))
    key(ring, start, scale=(0, 0, 0))
    key(ring, start + 4, scale=(0.3, 0.3, 0.3))
    key(ring, start + 18, scale=(1, 1, 1))
    key(ring, start + 22, scale=(0, 0, 0))
key(pin, 30, loc=(0, -0.15, 1.3), rot=(0, 0, -math.tau), scale=(0, 0, 0))
key(pin, 40, loc=(0, -0.7, 2.05), scale=(1.3, 1.3, 1.3))
key(pin, 46, loc=(0, -0.55, 1.6), rot=(0, 0, 0), scale=(1.15, 1.15, 0.82))
key(pin, 51, loc=(0, -0.45, 1.85), scale=(0.92, 0.92, 1.1))
key(pin, 56, loc=(0, -0.45, 1.75), scale=(1, 1, 1))
for f, deg in ((56, 0), (60, 16), (64, -13), (68, 0)):
    key(pin, f, rot=(0, math.radians(deg), 0))
show(s1, 1, 90)

# ---------- scene 2: mascot lands (91-180) ----------
s2 = group("scene2")
m2 = mascot("mascot_land", (0, 0, 9))
m2.parent = s2
key(m2, 91, loc=(0, 0, 9), scale=(0.9, 0.9, 1.15))
key(m2, 112, loc=(0, 0, 0), scale=(1.25, 1.25, 0.7))
key(m2, 125, loc=(0, 0, 0.7), scale=(0.92, 0.92, 1.1))
key(m2, 138, loc=(0, 0, 0), scale=(1.08, 1.08, 0.92))
key(m2, 148, scale=(1, 1, 1))
key(m2, 155, rot=(0, 0, 0))
key(m2, 165, rot=(0, math.radians(10), 0))
key(m2, 175, rot=(0, math.radians(-6), 0))
show(s2, 91, 180)

# ---------- scene 3: lipstick and nail polish (181-300) ----------
s3 = group("scene3")
lip = group("lipstick")
lip.parent = s3
cyl("case", (0, 0, -0.5), 0.42, 1.2, lip, 0.25)
cyl("ring", (0, 0, 0.2), 0.36, 0.25, lip, 0.7, bevel=0.03)
stick = cyl("stick", (0, 0, 0.3), 0.29, 0.9, lip, 0.4, bevel=0.12)
key(stick, 195, loc=(0, 0, 0.3))
key(stick, 230, loc=(0, 0, 0.75))
floating(lip, 181, 300, (-0.85, 0, 3.2), 0.18, 0, 0.5)
polish = group("polish")
polish.parent = s3
box("bottle", (0, 0, 0), (1.05, 0.7, 1.0), polish, 0.5, bevel=0.28)
cyl("neck", (0, 0, 0.58), 0.2, 0.18, polish, 0.7, bevel=0.02)
cyl("cap", (0, 0, 1.15), 0.26, 1.0, polish, 0.2)
floating(polish, 181, 300, (0.95, 0, 2.3), 0.18, 2, 0.4)
show(s3, 181, 300)

# ---------- scene 4: perfume, palette and brush (301-420) ----------
s4 = group("scene4")
perfume = group("perfume")
perfume.parent = s4
box("flask", (0, 0, 0), (1.3, 0.65, 1.35), perfume, 0.6, bevel=0.3)
cyl("collar", (0, 0, 0.78), 0.2, 0.22, perfume, 0.3, bevel=0.02)
ball("cap", (0, 0, 1.12), (0.34, 0.34, 0.3), perfume, 0.35)
floating(perfume, 301, 420, (-0.85, 0, 3.6), 0.15, 0, 0.35)
for i in range(7):  # mist
    puff = ball("mist", (0, 0, 0), (0.05 + 0.012 * i,) * 3, s4, 0.85)
    key(puff, 301, scale=(0, 0, 0))
    key(puff, 335 + 4 * i, loc=(-0.6, -0.2, 4.7), scale=(0, 0, 0))
    key(puff, 365 + 4 * i, loc=(0.1 + 0.2 * i, -0.2, 4.9 + 0.35 * math.sin(2 * i)),
        scale=(0.05 + 0.015 * i,) * 3)
    key(puff, 395 + 4 * i, scale=(0, 0, 0))
palette = group("palette")
palette.parent = s4
box("tray", (0, 0, 0), (2.0, 0.2, 1.15), palette, 0.3, bevel=0.08)
for col in range(3):
    for row in range(2):
        cyl("pan", (-0.6 + 0.6 * col, -0.12, -0.25 + 0.5 * row), 0.22, 0.08, palette,
            0.4 + 0.1 * col + 0.15 * row, (math.pi / 2, 0, 0), 0.02)
floating(palette, 301, 420, (0.55, 0, 1.9), 0.12, 2, 0.25)
brush = group("brush", (1.3, -0.6, 3.0))
brush.parent = s4
cyl("handle", (0, 0, 0.75), 0.09, 1.3, brush, 0.25, bevel=0.03)
cyl("ferrule", (0, 0, 0.03), 0.12, 0.28, brush, 0.75, bevel=0.02)
ball("bristles", (0, 0, -0.3), (0.2, 0.14, 0.32), brush, 0.4)
for i, f in enumerate(range(320, 421, 20)):
    side = -1 if i % 2 == 0 else 1
    key(brush, f, loc=(0.55 + 0.75 * side, -0.6, 2.65), rot=(0, math.radians(25 * side), 0))
show(s4, 301, 420)

# ---------- scene 5: compact mirror and peeking mascot (421-540) ----------
s5 = group("scene5")
mirror = group("mirror", (0, 0, 1))
mirror.parent = s5
face = (math.pi / 2, 0, 0)
disc = cyl("disc", (0, 0, 0), 1.65, 0.22, mirror, 0.9, face)
frame = torus("frame", (0, -0.1, 0), 1.65, 0.14, mirror, 0.35, face)
key(mirror, 421, loc=(0, 0, 0.3), rot=(math.radians(-90), 0, 0), scale=(0.6, 0.6, 0.6))
key(mirror, 455, loc=(0, 0, 3.4), rot=(0, 0, 0), scale=(1.08, 1.08, 1.08))
key(mirror, 465, scale=(1, 1, 1))
# ---------- Azizi Kala logo (traced in pixels from the logo image) ----------
def arc(cx, cy, r, a0, a1, n=32):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy - r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


LOGO_DOT = arc(592, 317, 96, 0, 354, 59)
LOGO_C = (arc(529, 745, 292, 270, 90, 48)  # outer curve, bottom to top
          + [(772, 453), (784, 459), (781, 471), (668, 603), (652, 613)]
          + arc(530, 747, 134, 90, 270)  # inner curve, top to bottom
          + [(545, 883), (558, 894), (681, 1020), (684, 1032), (673, 1037)])
LOGO_K = [(806, 625), (978, 625), (990, 633), (987, 647), (810, 826), (807, 837), (810, 846),
          (980, 1020), (982, 1032), (972, 1037), (795, 1037), (771, 1029), (612, 868),
          (602, 846), (603, 828), (612, 810), (777, 637), (790, 628)]


def linear(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def paint(mat_owner, rgb):
    mat_owner.data.materials[0].diffuse_color = (*(linear(v) for v in rgb), 1)


def slab(name, points, rgb, parent):
    """Extrude a flat logo shape in front of the round disc."""
    n = len(points)
    xz = [((x - 615) * 0.0027, (630 - y) * 0.0027) for x, y in points]
    verts = [(x, -0.24, z) for x, z in xz] + [(x, -0.1, z) for x, z in xz]
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    faces += [[k, k + n, (k + 1) % n + n, (k + 1) % n] for k in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    finish(obj, name, 0.5, parent, smooth=False)
    paint(obj, rgb)
    return obj


PINK, NAVY = (230, 10, 90), (13, 23, 48)
paint(disc, (255, 255, 255))
paint(frame, PINK)
logo_dot = slab("logo_dot", LOGO_DOT, PINK, mirror)
logo_c = slab("logo_c", LOGO_C, PINK, mirror)
logo_k = slab("logo_k", LOGO_K, NAVY, mirror)
# the two letters slide in from the sides, then the dot drops and bounces
for part, side in ((logo_c, -1), (logo_k, 1)):
    key(part, 455, loc=(3 * side, 0, 0), scale=(0, 0, 0))
    key(part, 470, loc=(-0.12 * side, 0, 0), scale=(1, 1, 1))
    key(part, 476, loc=(0, 0, 0))
key(logo_dot, 470, loc=(0, 0, 3), scale=(0, 0, 0))
key(logo_dot, 482, loc=(0, 0, -0.12), scale=(1, 1, 1))
key(logo_dot, 488, loc=(0, 0, 0.2))
key(logo_dot, 494, loc=(0, 0, 0))

show(s5, 421, END)
m5 = mascot("mascot_peek", (0, 0.8, 3))
key(m5, 470, loc=(0, 0.8, 3.0), rot=(0, 0, 0), scale=(0.7, 0.7, 0.7))
key(m5, 495, loc=(1.35, 0.8, 4.35), rot=(0, math.radians(32), 0), scale=(0.7, 0.7, 0.7))
show(m5, 470, END)

# ---------- camera and render settings ----------
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 65
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
target = group("target", (0, 0, 2.5))
track = cam.constraints.new("TRACK_TO")
track.target, track.track_axis, track.up_axis = target, "TRACK_NEGATIVE_Z", "UP_Y"
scene.camera = cam
# one continuous camera move, so the camera never jumps between scenes
key(cam, 1, loc=(0, -17, 3.8))
key(cam, END, loc=(0, -16, 3.5))

# ---------- transitions: items dive into the table, new ones spring out ----------
table = group("table")
for obj in list(scene.collection.objects):
    if obj.name.startswith(("podium", "stud")):
        obj.parent = table


def dive(root, cut):
    """Anticipation squash, hop, then a spinning dive into the table."""
    key(root, cut - 20, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1))
    key(root, cut - 16, scale=(1.15, 1.15, 0.78))
    key(root, cut - 10, loc=(0, 0, 0.9), rot=(0, 0, math.pi / 2), scale=(0.88, 0.88, 1.18))
    key(root, cut, loc=(0, 0, 0), rot=(0, 0, math.tau * 1.5), scale=(0.01, 0.01, 0.01))


def spring(root, cut):
    """Shoot out of the table with a spin and a jelly wobble."""
    key(root, cut + 1, loc=(0, 0, 0), rot=(0, 0, -math.tau), scale=(0.01, 0.01, 0.01))
    key(root, cut + 10, loc=(0, 0, 0.7), scale=(0.85, 0.85, 1.3))
    key(root, cut + 16, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1.18, 1.18, 0.82))
    key(root, cut + 21, scale=(0.95, 0.95, 1.08))
    key(root, cut + 25, scale=(1, 1, 1))


def boing(frame):
    key(table, frame - 3, scale=(1, 1, 1))
    key(table, frame + 1, scale=(1.09, 1.09, 0.88))
    key(table, frame + 6, scale=(0.95, 0.95, 1.07))
    key(table, frame + 11, scale=(1.02, 1.02, 0.98))
    key(table, frame + 15, scale=(1, 1, 1))


def burst(cut):
    for k in range(10):
        a = math.tau * k / 10
        spark = make_star(0.22)
        key(spark, cut, loc=(0.4 * math.cos(a), -1.2, 0.3), rot=(0, 0, 0), scale=(1, 1, 1))
        key(spark, cut + 14, loc=(2.3 * math.cos(a), -1.2, 2.0 + 1.6 * math.sin(a)), rot=(0, a + 3, 0))
        key(spark, cut + 22, scale=(0.01, 0.01, 0.01))
        show(spark, cut, cut + 22)


for root, cut in ((s1, 90), (s2, 180), (s3, 300), (s4, 420)):
    dive(root, cut)
    boing(cut)
    burst(cut)
for root, cut in ((s3, 180), (s4, 300)):
    spring(root, cut)

scene.render.engine = "BLENDER_WORKBENCH"
scene.view_settings.view_transform = "Standard"
shading = scene.display.shading
shading.light, shading.color_type = "STUDIO", "MATERIAL"
shading.show_shadows = shading.show_cavity = True
world = scene.world or bpy.data.worlds.new("world")
scene.world = world
world.color = (0.3, 0.3, 0.3)
scene.frame_start, scene.frame_end = 1, END
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
image = scene.render.image_settings
if hasattr(image, "media_type"):  # Blender 5.0+
    image.media_type = "VIDEO"
image.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.filepath = "//azizi_kala_blockout.mp4"
scene.frame_set(1)
print("Azizi Kala blockout ready")
