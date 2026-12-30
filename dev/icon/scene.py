import bpy, os, sys, json, math, numpy as np, time
import fish
from fish import C, ss
cfg = dict(res=512, spp=48, nx=1000, nv=800, yaw=-24, pitch=27, roll=0, bend=.10, bph=.9, out='f.exr', dist=6.0, sx=.0, sz=.0, scale=1.42)
for a in sys.argv[1:]:
    k, v = a.split('='); cfg[k] = v if isinstance(cfg.get(k), str) else int(v) if isinstance(cfg.get(k), int) and '.' not in v and k in ('res', 'spp', 'nx', 'nv') else float(v)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; t0 = time.time()

xs = np.linspace(-.1, 1.6, 1701); A = cfg['bend']
yc = A * ss(.15, 1.0, xs) * np.sin((xs - .18) * math.pi * cfg['bph']) 
dy = np.gradient(yc, xs); th = np.arctan(dy); ds = np.cos(th)
xcum = np.cumsum(ds) * (xs[1] - xs[0]); xcum -= np.interp(0, xs, xcum)
yint = np.cumsum(np.sin(th)) * (xs[1] - xs[0]); yint -= np.interp(0, xs, yint)
def deform(V):
    x = V[:, 0]; tx = np.interp(x, xs, th); cx = np.interp(x, xs, xcum); cy = np.interp(x, xs, yint)
    o = np.empty_like(V); o[:, 0] = cx - np.sin(tx) * V[:, 1]; o[:, 1] = cy + np.cos(tx) * V[:, 1]; o[:, 2] = V[:, 2]; return o

def mesh(name, V, Fq, mat, col=None, attrs={}, tri=None):
    me = bpy.data.meshes.new(name); nq = len(Fq); nt = 0 if tri is None else len(tri)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    lv = Fq.ravel(); ls = np.arange(nq) * 4
    if nt: lv = np.concatenate([lv, tri.ravel()]); ls = np.concatenate([ls, nq * 4 + np.arange(nt) * 3])
    me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv.astype(np.int32)); me.polygons.add(nq + nt); me.polygons.foreach_set('loop_start', ls.astype(np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(nq + nt, bool))
    if col is not None:
        a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.hstack([col, np.ones((len(col), 1))]).astype(np.float32).ravel())
    for k, v in attrs.items(): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob); me.materials.append(mat); return ob

def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes, nt.links
def attr(N, n):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = n; return a
HAZE = (.010, .085, .110)
def haze(N, Lk, sh, out):
    cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = cfg['dist'] - .30; mr.inputs['From Max'].default_value = cfg['dist'] + 1.5; mr.inputs['To Max'].default_value = .60
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*HAZE, 1); e.inputs[1].default_value = 1.2; mx = N.new('ShaderNodeMixShader')
    Lk.new(cd.outputs['View Z Depth'], mr.inputs['Value']); Lk.new(mr.outputs[0], mx.inputs[0]); Lk.new(sh, mx.inputs[1]); Lk.new(e.outputs[0], mx.inputs[2]); return mx.outputs[0]

m1, nt, N, Lk = nodes('body'); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
tc = N.new('ShaderNodeTexCoord')
def noise(sc, det=6, ro=.6):
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; Lk.new(tc.outputs['Object'], n.inputs['Vector']); return n
def mrange(s, a, b_, c, d):
    q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = a; q.inputs[2].default_value = b_; q.inputs[3].default_value = c; q.inputs[4].default_value = d; Lk.new(s, q.inputs[0]); return q.outputs[0]
n1, n2 = noise(9), noise(70, 5, .65); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk.new(mrange(n1.outputs[0], .3, .7, .86, 1.16), mu.inputs[0]); Lk.new(mrange(n2.outputs[0], .3, .7, .80, 1.20), mu.inputs[1])
vm0 = N.new('ShaderNodeVectorMath'); vm0.operation = 'SCALE'; Lk.new(attr(N, 'Col').outputs['Color'], vm0.inputs[0]); Lk.new(mu.outputs[0], vm0.inputs['Scale']); Lk.new(vm0.outputs[0], b.inputs['Base Color'])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .0022; n3 = noise(130, 4, .6); Lk.new(n3.outputs[0], bp.inputs['Height']); Lk.new(bp.outputs[0], b.inputs['Normal'])
Lk.new(attr(N, 'met').outputs['Fac'], b.inputs['Metallic']); ar = N.new('ShaderNodeMath'); ar.operation = 'ADD'; Lk.new(attr(N, 'rgh').outputs['Fac'], ar.inputs[0]); Lk.new(mrange(n2.outputs[0], .3, .7, -.07, .12), ar.inputs[1]); Lk.new(ar.outputs[0], b.inputs['Roughness'])
b.inputs['Coat Weight'].default_value = .55; b.inputs['Coat Roughness'].default_value = .12; b.inputs['Subsurface Weight'].default_value = .10; b.inputs['Subsurface Radius'].default_value = (.02, .008, .006); b.inputs['Subsurface Scale'].default_value = 1
if 'Thin Film Thickness' in b.inputs: b.inputs['Thin Film Thickness'].default_value = 330; b.inputs['Thin Film IOR'].default_value = 1.38
Lk.new(haze(N, Lk, b.outputs[0], o), o.inputs[0])

m2, nt, N, Lk = nodes('fin'); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); c = attr(N, 'Col').outputs['Color']; Lk.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .36; b.inputs['Coat Weight'].default_value = .4
tr = N.new('ShaderNodeBsdfTranslucent'); Lk.new(c, tr.inputs[0]); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .55; Lk.new(b.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2])
tp = N.new('ShaderNodeBsdfTransparent'); m3 = N.new('ShaderNodeMixShader'); Lk.new(attr(N, 'alp').outputs['Fac'], m3.inputs[0]); Lk.new(tp.outputs[0], m3.inputs[1]); Lk.new(haze(N, Lk, mx.outputs[0], o), m3.inputs[2]); Lk.new(m3.outputs[0], o.inputs[0])

V, F, cap, col, met, rgh = fish.body(cfg['nx'], cfg['nv'])
root = bpy.data.objects.new('root', None); S.collection.objects.link(root); obs = []
obs.append(mesh('body', deform(V), F, m1, col, {'met': met, 'rgh': rgh}, cap))
for k, (v, f, c_, al, ry) in fish.fins().items(): obs.append(mesh(k, deform(v), f, m2, c_, {'alp': al}))

ex, ez, er = fish.EYE; tt, bb = fish.TOP(ex), fish.BOT(ex); sn = (ez - (tt + bb) / 2) / ((tt - bb) / 2); yy = fish.WID(ex) * (1 - sn * sn) ** .56
def sphere(nu=160, nvv=200):
    u = np.linspace(0, np.pi, nu); v = np.linspace(0, 2 * np.pi, nvv, endpoint=False); U, W = np.meshgrid(u, v, indexing='ij')
    P_ = np.stack([np.sin(U) * np.cos(W), np.cos(U), np.sin(U) * np.sin(W)], -1); i = np.arange(nu - 1)[:, None]; j = np.arange(nvv)[None]; j2 = (j + 1) % nvv
    return P_, U, W, np.stack([i * nvv + j, i * nvv + j2, (i + 1) * nvv + j2, (i + 1) * nvv + j], -1).reshape(-1, 4)
m4, nt, N, Lk = nodes('eye'); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); Lk.new(attr(N, 'Col').outputs['Color'], b.inputs['Base Color']); Lk.new(attr(N, 'met').outputs['Fac'], b.inputs['Metallic']); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02; b.inputs['Coat IOR'].default_value = 1.6; ce = attr(N, 'cat'); b.inputs['Emission Color'].default_value = (1, .98, .94, 1); Lk.new(ce.outputs['Fac'], b.inputs['Emission Strength']); Lk.new(b.outputs[0], o.inputs[0])
Pp, U, W, Fe = sphere(); rr = np.sin(U); an = np.random.default_rng(3).random(200)
fib = .85 + .3 * np.interp((W * 32 / np.pi) % 64, np.arange(65), np.append(an[:64], an[0]))
up = np.sin(W)
ec = fish.mix(np.broadcast_to(C('#c98a34'), U.shape + (3,)), C('#8a5a4a'), ss(.68, .80, rr)); ec = fish.mix(ec, C('#5a2a26'), .75 * ss(.70, .92, rr) * ss(-.3, .8, up)); ec = fish.mix(ec, C('#3f7fc0'), .75 * ss(.80, .97, rr) * ss(.1, .8, up)); ec *= fib[..., None]
ec = fish.mix(ec, C('#fff0b0'), .7 * np.exp(-((rr - .665) / .022) ** 2)); ec = fish.mix(ec, np.array([.002, .003, .005]), ss(.645, .625, rr))
em = .55 * ss(.62, .66, rr)
cat = 2.6 * ss(.12, .06, np.sqrt(((rr * np.cos(W) + .30) / 1.35) ** 2 + (rr * np.sin(W) - .40) ** 2))
for sd in (-1, 1):
    v = Pp.copy(); v[..., 1] *= sd * .62; v = v.reshape(-1, 3) * er * 1.0 + np.array([ex, sd * (yy - er * .40), ez])
    obs.append(mesh('eye%d' % sd, deform(v), Fe, m4, np.clip(ec, 0, 1).reshape(-1, 3), {'met': em.ravel(), 'cat': cat.ravel()}))

for ob in obs: ob.parent = root
mid = .60
R = np.eye(4)
root.location = (0, 0, 0)
piv = bpy.data.objects.new('piv', None); S.collection.objects.link(piv); root.parent = piv; root.location = (-mid, 0, -.02)
piv.rotation_mode = 'QUATERNION'
from mathutils import Matrix, Vector
M = Matrix.Rotation(math.radians(cfg['pitch']), 4, 'Y') @ Matrix.Rotation(math.radians(cfg['yaw']), 4, 'Z') @ Matrix.Rotation(math.radians(cfg['roll']), 4, 'X')
piv.rotation_quaternion = M.to_quaternion()
bpy.context.view_layer.update()
def wp(p):
    q = deform(np.array([p], float))[0]; return root.matrix_world @ Vector(q)

def curve(name, pts, r, mat, cyc=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 10
    for q, p in zip(sp.points, pts): q.co = (*p[:3], 1); q.radius = p[3] if len(p) > 3 else 1
    ob = bpy.data.objects.new(name, cu); S.collection.objects.link(ob); cu.materials.append(mat); return ob
m5, nt, N, Lk = nodes('steel'); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.75, .78, .8, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .18; Lk.new(b.outputs[0], o.inputs[0])
m6, nt, N, Lk = nodes('line'); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.9, .97, .97, 1); b.inputs['Roughness'].default_value = .15; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.72, .95, .95, 1); e.inputs[1].default_value = .55; ad = N.new('ShaderNodeAddShader'); Lk.new(b.outputs[0], ad.inputs[0]); Lk.new(e.outputs[0], ad.inputs[1]); Lk.new(ad.outputs[0], o.inputs[0])
lipw = wp((.022, -.030, -.040)); eyeh = Vector((lipw.x - .012, lipw.y - .045, lipw.z + .062))
hk = [(eyeh.x, eyeh.y, eyeh.z), (eyeh.x - .004, eyeh.y, eyeh.z - .03), (eyeh.x - .014, eyeh.y, eyeh.z - .075), (eyeh.x - .004, eyeh.y + .002, eyeh.z - .118), (eyeh.x + .030, eyeh.y + .012, eyeh.z - .120), (eyeh.x + .045, eyeh.y + .03, eyeh.z - .088), (eyeh.x + .036, eyeh.y + .05, eyeh.z - .062)]
curve('hook', hk, .0045, m5)
a = np.linspace(0, 2 * np.pi, 13); curve('ring', [(eyeh.x + .008 * math.sin(t), eyeh.y + .003 * math.cos(t), eyeh.z + .007 + .008 * math.cos(t)) for t in a], .0032, m5)
top = Vector((eyeh.x + cfg.get('lx', .16), eyeh.y - .02, eyeh.z + 1.3))
curve('line', [tuple(eyeh.lerp(top, k) + Vector((-.030 * math.sin(math.pi * min(1, k * 1.4)), 0, .008))) for k in np.linspace(0, 1, 9)], cfg.get('lw', .0036), m6)

w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; Lk = nt.links; N.clear()
o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); g = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; cr = N.new('ShaderNodeValToRGB')
el = cr.color_ramp.elements; el[0].position = 0; el[0].color = (.03, .075, .085, 1); el[1].position = 1; el[1].color = (1.0, 1.0, .92, 1)
for p, c_ in ((.45, (.006, .055, .075)), (.62, (.02, .16, .19)), (.80, (.12, .42, .44)), (.90, (.62, .86, .80))): q = el.new(p); q.color = (*c_, 1)
Lk.new(g.outputs['Generated'], sp.inputs[0]); Lk.new(sp.outputs['Z'], mr.inputs['Value']); Lk.new(mr.outputs[0], cr.inputs[0]); Lk.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.35; Lk.new(bg.outputs[0], o.inputs[0])

def aim(ob, p, t): ob.location = p; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y')
def area(n, p, t, sz, e, c_, sy=None):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.color = c_; l.size = sz
    l.shape = 'DISK'
    ob = bpy.data.objects.new(n, l); S.collection.objects.link(ob); aim(ob, p, t); ob.visible_camera = False; ob.visible_glossy = n in ('key', 'rim', 'up'); return ob
area('key', (-1.6, -2.6, 2.0), (0, 0, 0), 1.0, 60, (1, .93, .82))
area('fill', (1.4, -3.0, .1), (0, 0, 0), 2.6, 20, (.85, .97, 1))
area('up', (-.2, -1.6, -2.4), (0, 0, 0), 2.4, cfg.get('up', 34), (1, .93, .88))
area('key2', (2.0, -2.2, 1.6), (.3, 0, -.1), 1.2, cfg.get('k2', 46), (1, .95, .88))
area('rim', (.8, 2.0, 1.5), (0, 0, .1), 1.2, 70, (.55, .92, 1))
l = bpy.data.lights.new('sun', 'SPOT'); l.energy = 420; l.color = (1, .97, .88); l.spot_size = math.radians(50); l.spot_blend = .6; l.shadow_soft_size = .02; l.use_nodes = True; nt = l.node_tree; N = nt.nodes; Lk = nt.links
em = next(n for n in N if n.type == 'EMISSION'); tc = N.new('ShaderNodeTexCoord'); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs['Scale'].default_value = 21
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.3; ad = N.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (1.5, 1.5, 1.5)
vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Smoothness'].default_value = .35; vo.inputs['Scale'].default_value = 1; pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 3.4; mu.inputs[2].default_value = .28
Lk.new(tc.outputs['Normal'], vm.inputs[0]); Lk.new(vm.outputs[0], nz.inputs['Vector']); Lk.new(nz.outputs['Color'], ad.inputs[0]); Lk.new(vm.outputs[0], ad.inputs[2]); Lk.new(ad.outputs[0], vo.inputs['Vector']); Lk.new(vo.outputs['Distance'], pw.inputs[0]); Lk.new(pw.outputs[0], mu.inputs[0]); Lk.new(mu.outputs[0], em.inputs['Strength'])
ob = bpy.data.objects.new('sun', l); S.collection.objects.link(ob); aim(ob, (-.5, -1.0, 3.6), (0, 0, 0))

cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co
cam.sensor_width = 36; cam.lens = 36 * cfg['dist'] / cfg['scale']; aim(co, (cfg['sx'], -cfg['dist'], cfg['sz']), (cfg['sx'], 0, cfg['sz']))
r = S.render; r.engine = 'CYCLES'; r.resolution_x = r.resolution_y = cfg['res']; r.film_transparent = True; S.cycles.samples = cfg['spp']; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.device = 'CPU'; S.cycles.transparent_max_bounces = 24; S.cycles.max_bounces = 8; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .015; S.cycles.sample_clamp_indirect = 6
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.filepath = os.path.join(os.getcwd(), cfg['out']); r.threads_mode = 'AUTO'
S.view_settings.view_transform = 'Standard'
print('setup', time.time() - t0); bpy.ops.render.render(write_still=True); print('done', time.time() - t0)
from bpy_extras.object_utils import world_to_camera_view as wc
im = bpy.data.images.load(r.filepath); q = np.empty(cfg['res'] ** 2 * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(cfg['res'], cfg['res'], 4)[::-1, :, 3] > .5
hy = 1 - wc(S, co, Vector(eyeh)).y; q[:int(max(0, hy) * cfg['res']) + 1] &= np.zeros((1, cfg['res']), bool) if cfg.get('cutline', 0) else True
xx = np.where(q.any(0))[0] / cfg['res']; zz = np.where(q.any(1))[0] / cfg['res']; print('bbox', xx.min().round(3), xx.max().round(3), zz.min().round(3), zz.max().round(3), 'done')
json.dump({k: list(wc(S, co, Vector(v)))[:2] for k, v in dict(hook=eyeh, lip=lipw, top=top).items()}, open(cfg['out'].replace('.exr', '.json'), 'w'))
