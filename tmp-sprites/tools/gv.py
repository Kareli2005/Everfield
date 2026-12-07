"""Everfield shared pixel toolkit. Usage: from gv import *  (run with PYTHONPATH=../../tools python3 -I is NOT needed; use sys.path insert).
Every sprite is indexed, <=16 colors (index 0 = transparent), crisp, no AA, isometric 2:1 (tile 64x32).
Outputs per sprite: <name>.ase (editable, multi-frame, durations), <name>.png (horizontal sheet), <name>.gif (preview), registered in manifest."""
import struct, zlib, os, json
from PIL import Image
from fit import fit

# ---- MASTER PALETTE (32). A sprite may use at most 16 of these (+ transparent). ----
MASTER = {
 'ol':'#1c2418',  # outline
 'g0':'#254a2a','g1':'#346b2c','g2':'#4a8a30','g3':'#6fa83a','g4':'#a3c94d',   # leaf/grass ramp
 'gd':'#3f7a36','gm':'#5c9a3f','gl':'#86b650',                                  # ground grass
 'w0':'#3b2616','w1':'#5d3d24','w2':'#84593a','w3':'#b07a4c','w4':'#d2a26b',    # wood/soil ramp
 'r0':'#7a1820','r1':'#bf2a2c','r2':'#ef6a54',                                  # red
 'y0':'#c8901e','y1':'#f0c038','y2':'#f8e47a',                                  # yellow/straw
 'o1':'#d9722b',                                                                # orange
 's0':'#4a4f5c','s1':'#7d8392','s2':'#b3b8c4',                                  # stone
 'b0':'#2f5f9e','b1':'#4f8fd0','b2':'#8cc6ec',                                  # water/sky
 'k':'#f3f1ea',                                                                 # white
 'p1':'#e8b48a','p0':'#b8805c',                                                 # skin
}

class Sprite:
    def __init__(self, name, w, h, frames=1, palette=None, durations=None):
        self.name, self.w, self.h = name, w, h
        self.keys = ['_'] + list(palette or [])           # index 0 transparent
        assert len(self.keys) <= 17, f"{name}: >16 colors"
        self.frames = [[[0]*w for _ in range(h)] for _ in range(frames)]
        self.durations = durations or [100]*frames
        self.f = 0
    def frame(self, i): self.f = i; return self
    def idx(self, k):
        if k in (None,'_',0): return 0
        if k not in self.keys:
            self.keys.append(k); assert len(self.keys) <= 17, f"{self.name}: >16 colors"
        return self.keys.index(k)
    def put(self, x, y, k):
        if 0 <= x < self.w and 0 <= y < self.h: self.frames[self.f][y][x] = self.idx(k)
    def get(self, x, y):
        return self.frames[self.f][y][x] if 0 <= x < self.w and 0 <= y < self.h else 0
    def rect(self, x, y, w, h, k):
        for j in range(h):
            for i in range(w): self.put(x+i, y+j, k)
    def line(self, x0, y0, x1, y1, k):
        dx, dy = abs(x1-x0), -abs(y1-y0); sx = 1 if x0<x1 else -1; sy = 1 if y0<y1 else -1; e = dx+dy
        while True:
            self.put(x0, y0, k)
            if x0==x1 and y0==y1: break
            e2 = 2*e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy
    def ellipse(self, cx, cy, rx, ry, k, fn=None):
        for y in range(int(cy-ry)-1, int(cy+ry)+2):
            for x in range(int(cx-rx)-1, int(cx+rx)+2):
                if ((x+.5-cx)/rx)**2 + ((y+.5-cy)/ry)**2 <= 1: self.put(x, y, fn(x,y) if fn else k)
    def diamond(self, cx, cy, hw, hh, k, fn=None):
        """isometric top face, 2:1 ratio when hw=2*hh"""
        for y in range(int(cy-hh)-1, int(cy+hh)+2):
            for x in range(int(cx-hw)-1, int(cx+hw)+2):
                if abs(x+.5-cx)/hw + abs(y+.5-cy)/hh <= 1: self.put(x, y, fn(x,y) if fn else k)
    def iso_box(self, cx, ytop, hw, hh, height, top, left, right, edge=None):
        """isometric box: top diamond centred (cx, ytop+hh), walls of `height` pixels"""
        self.diamond(cx, ytop+hh, hw, hh, top)
        for x in range(int(cx-hw), int(cx+hw)):
            t = hh*(1-abs(x+.5-cx)/hw)           # half-height of diamond at this column
            ybot = int(ytop+hh+t)               # lower edge of top face
            for y in range(ybot, ybot+height):
                self.put(x, y, left if x+.5 < cx else right)
        if edge:
            self.line(int(cx-hw), int(ytop+hh), int(cx), int(ytop+2*hh)-1, edge)
            self.line(int(cx), int(ytop+2*hh)-1, int(cx+hw)-1, int(ytop+hh), edge)
    def outline(self, k='ol', skip=()):
        """1px outline around the silhouette of the current frame (uses key k)."""
        src = [row[:] for row in self.frames[self.f]]
        for y in range(self.h):
            for x in range(self.w):
                if src[y][x]: continue
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny = x+dx,y+dy
                    if 0<=nx<self.w and 0<=ny<self.h and src[ny][nx]:
                        self.put(x, y, k); break
    def copy_frame(self, src, dst):
        self.frames[dst] = [r[:] for r in self.frames[src]]
    def flip_h(self, src, dst):
        self.frames[dst] = [r[::-1] for r in self.frames[src]]
    def rgba(self, f):
        cols = [(0,0,0,0)] + [tuple(int(MASTER[k][i:i+2],16) for i in (1,3,5))+(255,) for k in self.keys[1:]]
        return cols, self.frames[f]
    # ---- export ----
    def save(self, folder):
        os.makedirs(folder, exist_ok=True)
        fit(self, folder)
        base = os.path.join(folder, self.name)
        cols = [(0,0,0,0)] + [tuple(int(MASTER[k][i:i+2],16) for i in (1,3,5))+(255,) for k in self.keys[1:]]
        n = len(self.frames)
        def ch(t,d): return struct.pack("<IH", len(d)+6, t)+d
        pal = struct.pack("<III8x", len(cols), 0, len(cols)-1) + b"".join(struct.pack("<HBBBB",0,*c) for c in cols)
        lay = struct.pack("<HHHHHHB3x",3,0,0,0,0,0,255)+struct.pack("<H",len(self.name[:30]))+self.name[:30].encode()
        out = b""
        for i,fr in enumerate(self.frames):
            cel = struct.pack("<HhhBHh5xHH",0,0,0,255,2,0,self.w,self.h)+zlib.compress(bytes(v for r in fr for v in r))
            chunks = (ch(0x2019,pal)+ch(0x2004,lay) if i==0 else b"") + ch(0x2005,cel)
            cnt = 3 if i==0 else 1
            out += struct.pack("<IHHH2xI",16+len(chunks),0xF1FA,min(cnt,0xFFFF),self.durations[i],cnt)+chunks
        hdr = struct.pack("<IHHHHHIHII",128+len(out),0xA5E0,n,self.w,self.h,8,1,100,0,0)+struct.pack("<B3xHBBhhHH",0,len(cols),1,1,0,0,16,16)+b"\0"*84
        open(base+".ase","wb").write(hdr+out)
        imgs=[]
        for i in range(n):
            im = Image.new("RGBA",(self.w,self.h)); im.putdata([cols[v] for r in self.frames[i] for v in r]); imgs.append(im)
        sheet = Image.new("RGBA",(self.w*n,self.h))
        for i,im in enumerate(imgs): sheet.paste(im,(i*self.w,0))
        sheet.save(base+".png")
        if n>1:
            gifs=[im.resize((self.w*4,self.h*4),Image.NEAREST) for im in imgs]
            gifs[0].save(base+".gif",save_all=True,append_images=gifs[1:],duration=self.durations,loop=0,disposal=2,transparency=0)
        # preview for humans (4x, light bg) of first frame
        pv = Image.new("RGBA",(self.w*4,self.h*4),(200,220,200,255)); pv.alpha_composite(imgs[0].resize((self.w*4,self.h*4),Image.NEAREST)); pv.save(base+".preview.png")
        used = sorted({v for fr in self.frames for r in fr for v in r if v})
        mf = os.path.join(os.path.dirname(os.path.abspath(folder)) if False else folder, "manifest.json")
        data = json.load(open(mf)) if os.path.exists(mf) else {}
        data[self.name] = dict(w=self.w,h=self.h,frames=n,durations=self.durations,colors=len(used))
        json.dump(data,open(mf,"w"),indent=1)
        return base

def noise(x, y, s=0):
    """deterministic 0..1 hash noise"""
    return ((x*73856093) ^ (y*19349663) ^ (s*83492791)) % 1000 / 1000
