# engine: pillow
# Frocks Shorts — Kenapa kapal baja bisa mengapung, paku tenggelam?
# 60 detik, 24 fps, 9:16. Dirender oleh Frender / Pillow.
from PIL import Image, ImageDraw, ImageFont
import os, math

W, H, FPS, FRAMES = 720, 1280, 24, 1440
ASSET_DIR = os.path.join(os.getcwd(), "assets")
SPRITE_PATH = os.path.join(ASSET_DIR, "frocks-sprites.svg")
SPRITE_FRAMES = []
POSES = {
    "idle": 0, "talk": 1, "surprise": 2, "point": 3,
    "explain": 4, "think": 5, "look-up": 6, "look-down": 7,
    "walk-a": 8, "walk-b": 9, "thumb": 10, "worried": 11,
    "laugh": 12, "hands-up": 13, "present": 14, "confident": 15,
}
def load_frocks():
    # Rasterisasi SVG sprite sheet sekali; ambil 16 sel 4x4.
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError("cairosvg diperlukan untuk membaca sprite sheet Frocks") from exc
    png = cairosvg.svg2png(url=SPRITE_PATH, output_width=800, output_height=800)
    import io
    sheet = Image.open(io.BytesIO(png)).convert("RGBA")
    frames = []
    for row in range(4):
        for col in range(4):
            cell = sheet.crop((col*200+8, row*200+8, col*200+192, row*200+192))
            # Hapus latar putih kartu agar karakter bisa diletakkan di atas scene.
            px = cell.load()
            for yy in range(cell.height):
                for xx in range(cell.width):
                    rr,gg,bb,aa = px[xx,yy]
                    if rr > 242 and gg > 242 and bb > 242:
                        px[xx,yy] = (rr,gg,bb,0)
            frames.append(cell)
    return frames
FROCKS_FRAMES = load_frocks()
def current_pose(t, gesture=0):
    # Pergantian pose nyata dari sprite sheet, bukan rotasi satu gambar.
    if gesture == 1: return POSES["talk"] if int(t*5)%2 else POSES["explain"]
    if gesture == 2: return POSES["think"] if int(t*2)%3 else POSES["look-up"]
    if gesture == 3: return POSES["point"] if int(t*3)%2 else POSES["present"]
    if 8 <= t < 16: return POSES["idle"]
    if 16 <= t < 23: return POSES["surprise"] if t < 18 else POSES["worried"]
    if 23 <= t < 31: return POSES["think"]
    if 31 <= t < 42: return POSES["explain"]
    if 42 <= t < 51: return POSES["hands-up"]
    if 51 <= t < 56: return POSES["look-down"]
    return POSES["confident"]
def font(size, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()
def ease(a,b,t):
    x=max(0,min(1,(t-a)/(b-a))); return x*x*(3-2*x)
def mix(a,b,p): return tuple(int(a[i]*(1-p)+b[i]*p) for i in range(3))
def load_frocks():
    canvas=Image.new("RGBA",(1536,2730),(0,0,0,0))
    for name,(x,y) in PARTS:
        p=os.path.join(ASSET_DIR,name+".png")
        if not os.path.isfile(p): raise FileNotFoundError("Aset karakter Frocks hilang: "+p)
        canvas.alpha_composite(Image.open(p).convert("RGBA"),(x,y))
    crop=canvas.crop(canvas.getbbox())
    h=590; return crop.resize((int(crop.width*h/crop.height),h),Image.Resampling.LANCZOS)
FROCKS=load_frocks()
def centered(d,xy,s,f,fill=(255,255,255,255),sw=3):
    d.text(xy,s,font=f,fill=fill,anchor="mm",stroke_width=sw,stroke_fill=(5,18,35,230))
def panel_title(d, title, sub=None):
    centered(d,(W//2,105),title,font(37),(255,255,255,255),4)
    if sub: centered(d,(W//2,160),sub,font(23),(255,224,92,255),3)
def draw_ship(d,cx,cy,scale=1.0):
    # Kapal kontainer kartun, sisi dan geladak.
    w=int(530*scale); h=int(220*scale); x=cx-w//2; y=cy-h//2
    d.polygon([(x,y+int(h*.55)),(x+w,y+int(h*.55)),(x+w-int(55*scale),y+h),(x+int(95*scale),y+h)],fill=(13,52,82),outline=(3,25,45),width=max(2,int(5*scale)))
    d.polygon([(x+int(25*scale),y+int(h*.48)),(x+w-int(10*scale),y+int(h*.48)),(x+w-int(55*scale),y+int(h*.67)),(x+int(70*scale),y+int(h*.67))],fill=(224,74,55))
    colors=[(242,160,55),(43,127,184),(231,235,239),(37,157,139),(210,91,72)]
    cw=int(82*scale); ch=int(65*scale)
    for row in range(2):
        for j in range(5):
            xx=x+int(85*scale)+j*int(87*scale); yy=y+int(48*scale)+row*int(68*scale)
            d.rounded_rectangle((xx,yy,xx+cw,yy+ch),radius=5,fill=colors[(j+row)%len(colors)],outline=(245,245,245),width=max(1,int(2*scale)))
    d.rectangle((x+int(390*scale),y-int(12*scale),x+int(465*scale),y+int(52*scale)),fill=(238,243,246))
def draw_nail(d,cx,cy,scale=1,angle=0):
    # Paku baja diagonal.
    length=260*scale; half=18*scale
    dx=math.sin(angle)*length/2; dy=math.cos(angle)*length/2
    x1,y1=cx-dx,cy-dy; x2,y2=cx+dx,cy+dy
    d.line((x1,y1,x2,y2),fill=(205,218,229),width=max(5,int(half*2)))
    d.ellipse((x1-half*1.7,y1-half*1.7,x1+half*1.7,y1+half*1.7),fill=(145,164,182),outline=(245,250,255),width=3)
    d.polygon([(x2-9,y2),(x2+9,y2),(x2,y2+28*scale)],fill=(235,241,246))
def draw_water(d,level,phase=0):
    d.rectangle((0,int(level),W,H),fill=(5,94,151))
    d.rectangle((0,int(level),W,int(level+35)),fill=(15,160,207))
    for k in range(6):
        y=level+55+k*125
        pts=[]
        for x in range(-20,W+30,20): pts.append((x,y+int(8*math.sin(x*.025+phase+k))))
        d.line(pts,fill=(77,198,226),width=3)
def draw_frocks(im,t,scale=1.0,side="left",gesture=0):
    idx = current_pose(t, gesture)
    char = FROCKS_FRAMES[idx].copy()
    h = int(590*scale)
    char = char.resize((int(char.width*h/char.height),h),Image.Resampling.LANCZOS)
    # Animasi hidup ringan: bob dan squash bergantian sambil frame pose berubah.
    phase = int(t*8) % 4
    if gesture == 1 and phase in (1,2):
        char = char.resize((int(char.width*1.015), int(char.height*.99)), Image.Resampling.BICUBIC)
    bob = int(4*math.sin(t*5))
    x = 24 if side == "left" else W-char.width-24
    y = H-char.height-28+bob
    im.alpha_composite(char,(x,y))
def scene_background(t,base=(24,100,158)):
    im=Image.new("RGBA",(W,H),(0,0,0,255)); d=ImageDraw.Draw(im,"RGBA")
    # langit cerah dengan gradasi pita
    for y in range(H):
        p=y/H; c=mix((20,115,205),(5,40,90),p*.9)
        d.line((0,y,W,y),fill=(*c,255))
    d.ellipse((520,110,650,240),fill=(255,226,133,255))
    for x,y,r in [(100,210,55),(290,155,40),(430,280,48)]:
        d.ellipse((x-r,y-r//3,x+r,y+r//3),fill=(255,255,255,170))
    return im
def frame(i):
    t=i/FPS
    im=scene_background(t); d=ImageDraw.Draw(im,"RGBA")
    # Segmen 1: hook di dermaga.
    if t<8:
        d.rectangle((0,800,W,H),fill=(8,74,113,255)); draw_water(d,850,t)
        draw_ship(d,410,770,.75)
        draw_frocks(im,t,.82,"left",1)
        panel_title(d,"KOK KAPAL BAJA","BERAT BANGET BISA MENGAPUNG?")
        centered(d,(500,390),"?!",font(100),(255,225,65,255),6)
    # Segmen 2: kapal mengapung.
    elif t<16:
        draw_water(d,650,t)
        draw_ship(d,365,635,.92)
        for x in (170,360,550):
            d.polygon([(x,980),(x-25,1030),(x+25,1030)],fill=(255,219,56,255))
            d.rectangle((x-8,1030,x+8,1110),fill=(255,219,56,255))
        panel_title(d,"KAPAL TERBUAT DARI BAJA","TAPI TETAP MENGAPUNG!")
    # Segmen 3: paku tenggelam.
    elif t<23:
        draw_water(d,460,t)
        draw_nail(d,360,810,1.25,.22+ease(16,23,t)*.18)
        for k in range(9):
            x=110+(k*73)%510; y=520+(k*97)%550
            d.ellipse((x,y,x+12,y+12),outline=(160,236,255,190),width=3)
        panel_title(d,"SEDANGKAN PAKU KECIL...","MALAH TENGGELAM!")
    # Segmen 4: Frocks mengungkap rahasia.
    elif t<31:
        d.rectangle((40,300,680,1030),fill=(5,31,66,210),outline=(78,189,242,255),width=5)
        draw_frocks(im,t,.85,"left",2)
        centered(d,(470,450),"RAHASIANYA",font(43),(255,226,74,255),4)
        centered(d,(470,525),"ADA PADA",font(40))
        centered(d,(470,600),"BENTUK &",font(49),(255,226,74,255),4)
        centered(d,(470,670),"VOLUME!",font(54),(255,226,74,255),4)
    # Segmen 5: potongan lambung kapal berongga.
    elif t<42:
        d.rectangle((70,330,650,990),fill=(6,47,87,230),outline=(86,199,244,255),width=4)
        # lambung berongga dan udara
        d.polygon([(130,500),(590,500),(520,790),(210,790)],fill=(27,93,130),outline=(240,245,255),width=8)
        d.polygon([(160,530),(560,530),(500,740),(230,740)],fill=(109,213,239),outline=(255,255,255),width=3)
        centered(d,(360,625),"UDARA",font(50),(255,255,255,255),4)
        centered(d,(360,850),"LAMBUNG BERONGGA",font(28),(255,224,76,255),3)
        panel_title(d,"KAPAL PUNYA RUANG BESAR","YANG BERISI UDARA")
    # Segmen 6: gaya apung.
    elif t<51:
        draw_water(d,760,t)
        draw_ship(d,360,700,.9)
        for x in (180,360,540):
            d.line((x,1040,x,870),fill=(255,225,67,255),width=12)
            d.polygon([(x,850),(x-23,890),(x+23,890)],fill=(255,225,67,255))
        panel_title(d,"KAPAL MENDESAK BANYAK AIR","AIR MEMBERI GAYA KE ATAS!")
    # Segmen 7: perbandingan paku dan kapal.
    elif t<56:
        d.rounded_rectangle((30,300,345,980),radius=24,fill=(5,61,102,220),outline=(100,208,240,255),width=4)
        d.rounded_rectangle((375,300,690,980),radius=24,fill=(5,61,102,220),outline=(100,208,240,255),width=4)
        draw_ship(d,190,610,.48); draw_nail(d,530,640,.8,.1)
        centered(d,(185,840),"KAPAL",font(38),(255,228,80,255),3)
        centered(d,(530,840),"PAKU",font(38),(255,228,80,255),3)
        centered(d,(360,1080),"VOLUME AIR YANG DIPINDAHKAN BERBEDA!",font(23),(255,255,255,255),3)
    # Segmen 8: kesimpulan.
    else:
        draw_frocks(im,t,1.0,"left",3)
        d.rounded_rectangle((300,370,690,850),radius=30,fill=(5,35,75,220),outline=(255,221,76,255),width=5)
        centered(d,(495,470),"JADI...",font(42),(255,226,72,255),4)
        centered(d,(495,560),"BUKAN BAJANYA",font(30))
        centered(d,(495,620),"YANG RINGAN",font(34),(255,226,72,255),3)
        centered(d,(495,720),"TAPI BENTUK",font(34))
        centered(d,(495,780),"KAPALNYA!",font(42),(255,226,72,255),4)
    # Caption dinamis bawah, tiap scene ringkas.
    captions=[
      (0,8,"Kapal baja berat banget... kok bisa mengapung?"),
      (8,16,"Kapal besar ini tetap mengapung di laut."),
      (16,23,"Tapi paku baja kecil justru tenggelam."),
      (23,31,"Jawabannya ada pada bentuk dan volume."),
      (31,42,"Lambung kapal berongga dan berisi udara."),
      (42,51,"Kapal memindahkan banyak air; air mendorong ke atas."),
      (51,56,"Paku padat memindahkan air jauh lebih sedikit."),
      (56,60,"Bentuk kapal membuat massa jenis rata-ratanya lebih kecil dari air!")
    ]
    cap=next(s for a,b,s in captions if a<=t<b)
    d.rounded_rectangle((24,1120,696,1240),radius=22,fill=(2,13,29,220),outline=(104,185,224,150),width=2)
    # wrap caption into 2 lines
    words=cap.split(); lines=[]; cur=""
    for word in words:
        test=(cur+" "+word).strip()
        if d.textbbox((0,0),test,font=font(25))[2] > 620:
            lines.append(cur); cur=word
        else: cur=test
    if cur: lines.append(cur)
    for j,line in enumerate(lines[:2]):
        centered(d,(360,1160+j*38),line,font(25),(255,255,255,255),2)
    # Progress bar.
    d.rounded_rectangle((24,30,696,42),radius=6,fill=(255,255,255,80))
    d.rounded_rectangle((24,30,24+int(672*t/60),42),radius=6,fill=(255,221,68,255))
    return im.convert("RGB")

# Audio integration: render workflow fetches the approved ElevenLabs narration and muxes it into the final MP4.
