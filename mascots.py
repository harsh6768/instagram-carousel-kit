"""The mascots: 13 cute robot animals, each in its own colours or one of 8 more.

    import mascots
    svg = mascots.svg("frog", "pink")
    svg = mascots.svg("frog", "pink", look="3d")

`python3 carousel.py mascots` lists the names. To add a colour, add a line to
COLOURS. To add a mascot, draw it in draw() on a 640x640 canvas, add its name
to NAMES and say in PARTS which of its colours may change. The 3D look is a
picture for each mascot and colour, in mascots3d/, such as frog-pink.webp.
"""
import math, re
from pathlib import Path

NAMES = ["frog", "penguin", "gecko", "chameleon", "bunny", "owl", "cat", "dog", "panda", "fox", "bear", "koala", "lion"]

# fur, shade, line, inner ear, eye glow, eye, accessory, accessory line
COLOURS = {
    "lilac": ("#d6c5ff", "#b39af0", "#7d62c4", "#ffabc0", "#ff9ccb", "#d8468f", "#3fd0ae", "#1c8a70"),
    "white": ("#ffffff", "#d5dcee", "#6b7596", "#ffb3c6", "#8fd0ff", "#2f78d8", "#ff6468", "#b52d3e"),
    "pink": ("#ffbfd6", "#f590b4", "#c2527f", "#fff0f5", "#c3b2ff", "#6d4fe0", "#6f8bff", "#3a55c9"),
    "blue": ("#a9dcff", "#74b9ec", "#3579b3", "#ffc0d0", "#ffc04a", "#d9741c", "#ff8a66", "#b9482d"),
    "mint": ("#aef0d2", "#74d3a9", "#2f8f68", "#ffc0d0", "#ff9ccb", "#d8468f", "#a57fff", "#5b3bb8"),
    "peach": ("#ffcfa8", "#f7a872", "#c06a34", "#fff0e2", "#7df0dc", "#1f9c8c", "#3fb8d8", "#1c7490"),
    "yellow": ("#ffe58a", "#f5c24c", "#b98a1c", "#ffc0c8", "#7cc8ff", "#2f78d8", "#ff6468", "#b52d3e"),
    "navy": ("#5a6bb8", "#404e94", "#27316b", "#ff9fb8", "#7dfbe8", "#1fa99a", "#ffcf4a", "#b9861c"),
}
CLASSIC = "classic"
LOOKS = ["2d", "3d"]

# Which colours in each drawing change, and to what. See roles() for the names.
PARTS = {
    "frog": "f6ffdf=cream 7fe36b=fur 4fbf4d=shade 2f8f3c=line 5cc957=mid ffc247=glow c9701f=eye 9a78ff=acc 5b3bb8=accline",
    "penguin": "4b5da8=fur 34437f=shade 232f63=line 6fd0ff=glow 2f7fd6=eye 46d6c2=acc 1fa796=accmid 2bb5a4=accmid 14786d=accline ff6468=acc d63f4c=accmid b52d3e=accline",
    "gecko": "ffd95e=fur f5ab3a=shade c97a1c=line ffc04a=mid ff9f3a=shade 9468e0=patch ff9a5a=glow d2492f=eye ff6468=acc b52d3e=accline",
    "chameleon": "45d8b4=fur 22a992=shade 12796c=line 28b39b=shade ffb05a=glow d2592f=eye ff8a66=acc e0603f=accmid b9482d=accline",
    "bunny": "d6c5ff=fur b39af0=shade 7d62c4=line ffabc0=inner ff9ccb=glow d8468f=eye 3fd0ae=acc 2bb594=accmid 1c8a70=accline",
    "owl": "8490ff=fur 5f6ae0=shade 3f48b0=line ffc04a=glow e07a1c=eye ff7468=acc c23d38=accline",
    "cat": "6fe3cd=fur 3fbfa6=shade 1f8a78=line ffabc0=inner b9ef62=glow 3f9e3a=eye",
    "dog": "ffd07f=fur efa94c=shade b9762a=line b9713a=patch 7d4519=patchline 7cc8ff=glow 2f78d8=eye ff6468=acc b52d3e=accline",
    "panda": "cfd8ee=tint 4a5070=line eef2fb=pale 3d4262=patch 272b45=patchline 5a6088=shade 7df0dc=glow 1f9c8c=eye 62dc9c=acc 2c8f5b=accline",
    "fox": "ff9a52=fur ea6f2c=shade b34d17=line 3f3a58=patchline 4a4468=patch ffd057=glow d97a18=eye 5b86ff=acc 355fd6=accmid 27479f=accline",
    "bear": "c98a5c=fur a5683d=shade 74431f=line ffb765=glow b5611d=eye 5b8dff=acc 3a68dc=accmid 4a7af2=accmid 27479f=accline",
    "koala": "b7c1d8=fur 93a0bd=shade 616e8f=line 8d9ab8=mid ffc6d6=inner c3b2ff=glow 6d4fe0=eye a57fff=acc 8a5ff0=accmid 5b3bb8=accline",
    "lion": "ffd66b=fur f2ad3a=shade b9761c=line f08038=patch d9672a=patchline b04f16=patchline ffabc0=inner 6fe0cc=glow 1f8f80=eye",
}


def mix(a, b, t):
    pair = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(*pair))


def roles(colour):
    fur, shade, line, inner, glow, eye, acc, accline = COLOURS[colour]
    return {"fur": fur, "shade": shade, "line": line, "inner": inner, "glow": glow, "eye": eye, "acc": acc,
            "accline": accline, "accmid": mix(acc, accline, .4), "mid": mix(fur, shade, .6), "patch": mix(shade, line, .55),
            "cream": "#fff8ee", "patchline": mix(line, "#1b1d38", .3), "tint": mix(fur, shade, .5), "pale": mix("#ffffff", fur, .3)}


def picture(name, colour=CLASSIC):
    return Path(__file__).resolve().parent / "mascots3d" / f"{name}-{colour}.webp"


def svg(name, colour=CLASSIC, ground=True, box="0 0 640 640", look="2d"):
    """A full <svg> of one mascot. ground adds the soft shadow under the feet."""
    if look == "3d":
        inner = (el(320, 590, 170, 17, "#28305c", o=.13) if ground else "") + f'<image href="{picture(name, colour).as_uri()}" width="640" height="640"/>'
    else:
        inner = draw(name, "m", ground)
    if look == "2d" and colour != CLASSIC:
        new = roles(colour)
        if name == "penguin" and colour == "white":
            new["fur"] = "#dfe6f4"  # so the white face still shows
        swap = {f"#{old}": new[role] for old, role in (part.split("=") for part in PARTS[name].split())}
        inner = re.sub(r"#[0-9a-f]{6}\b", lambda m: swap.get(m[0], m[0]), inner)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{inner}</svg>'


# Drawing helpers: ellipse, path, limb and soft square.
INK='#232544'; GL='#4ff0dc'
def el(x,y,a,b,f,s=None,w=5,r=0,o=1): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}"' if s else '')+(f' transform="rotate({r} {x} {y})"' if r else '')+(f' opacity="{o}"' if o!=1 else '')+'/>'
def pa(d,f='none',s=None,w=5,o=1): return f'<path d="{d}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if s else '')+(f' opacity="{o}"' if o!=1 else '')+'/>'
def limb(d,f,s,w): return pa(d,'none',s,w+10)+pa(d,'none',f,w)
def sq(cx,cy,a,b,p=2.5): # soft squircle path
    q=[]
    for i in range(72):
        t=2*math.pi*i/72; c,n=math.cos(t),math.sin(t); q.append(f'{cx+a*math.copysign(abs(c)**(2/p),c):.1f},{cy+b*math.copysign(abs(n)**(2/p),n):.1f}')
    return 'M'+'L'.join(q)+'Z'
class Pet:
    def __init__(s,id): s.id=id; s.n=0; s.defs=''
    def solid(s,d,f,dark,line,cx,cy,a,b,inner=''): # shape with a soft shadow on the lower right, a glow on the top left
        s.n+=1; k=f'{s.id}{s.n}'; s.defs+=f'<clipPath id="{k}"><path d="{d}"/></clipPath>'
        return f'<path d="{d}" fill="{f}"/><g clip-path="url(#{k})"><path d="M{cx-2*a} {cy-2*b}H{cx+2*a}V{cy+2*b}H{cx-2*a}ZM{cx-a*1.14} {cy-b*.16}a{a*1.07} {b*1.05} 0 1 0 {a*2.14} 0a{a*1.07} {b*1.05} 0 1 0 {-a*2.14} 0Z" fill="{dark}" fill-rule="evenodd" opacity=".55"/>{inner}</g>'+pa(d,'none',line,5)
    def eye(s,x,y,a,b,lo,mid): 
        s.n+=1; k=f'{s.id}e{s.n}'; s.defs+=f'<linearGradient id="{k}" x1="0" y1="0" x2="0" y2="1"><stop offset=".2" stop-color="#1b1d38"/><stop offset=".62" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/></linearGradient>'
        return el(x,y,a,b,f'url(#{k})')+el(x+a*.3,y-b*.38,a*.32,b*.3,'#fff')+el(x-a*.36,y+b*.42,a*.15,a*.15,'#fff')+pa(f'M{x-a*.1} {y+b*.72}Q{x+a*.4} {y+b*.7} {x+a*.6} {y+b*.35}','none','#fff',4,.45)
def screen(ic,y=452): return f'<rect x="284" y="{y-26}" width="72" height="54" rx="15" fill="#d5dcec" stroke="#8f9abb" stroke-width="4"/><rect x="291" y="{y-19}" width="58" height="40" rx="10" fill="{INK}"/>'+pa({'heart':f'M320 {y+13}C296 {y-2} 304 {y-14} 313 {y-12}Q318 {y-11} 320 {y-6}Q322 {y-11} 327 {y-12}C336 {y-14} 344 {y-2} 320 {y+13}Z','smile':f'M303 {y-3}q6 -9 12 0M325 {y-3}q6 -9 12 0M310 {y+8}q10 8 20 0','bolt':f'M324 {y-14}l-12 15h16l-12 14','crown':f'M303 {y+12}v-20l9 8l8 -13l8 13l9 -8v20Z','code':f'M309 {y-7}l-8 8l8 8M331 {y-7}l8 8l-8 8M323 {y-9}l-6 20','term':f'M302 {y-7}l9 8l-9 8M317 {y+10}h18'}[ic],'none',GL,5)
def antenna(y): return pa(f'M320 {y}V{y-42}','none','#9aa5c4',8)+el(320,y-52,15,15,GL,'#1fb9ab',4)+el(315,y-57,4,4,'#fff')
def scarf(f,d,l,side): return pa(sq(320,383,104,21,3),f,l)+pa(f'M{320+side*40} 392q{side*6} 40 {side*2} 74q{side*18} 10 {side*36} -2q{side*4} -42 {side*-4} -74Z',f,l)+pa(f'M250 390Q320 408 390 390','none',d,5,.7)
def phones(f,l): return ''.join(f'<rect x="{320+s*205-(15 if s>0 else 25)}" y="196" width="40" height="92" rx="19" fill="{INK}"/><rect x="{320+s*224-16}" y="204" width="32" height="76" rx="15" fill="{f}" stroke="{l}" stroke-width="5"/>'+el(320+s*230,242,5,16,GL) for s in(-1,1))
def draw(w, id='z', ground=True):
    P=Pet(id+w); o=''; hy=235
    c={'owl':('#8490ff','#5f6ae0','#3f48b0','#fff3df','#ffb234'),'cat':('#6fe3cd','#3fbfa6','#1f8a78','#fff8ec','#fff8ec'),'dog':('#ffd07f','#efa94c','#b9762a','#fff8ec','#fff8ec'),
     'panda':('#ffffff','#cfd8ee','#4a5070','#eef2fb','#3d4262'),'fox':('#ff9a52','#ea6f2c','#b34d17','#fff6e8','#3f3a58'),'bear':('#c98a5c','#a5683d','#74431f','#ffe9cc','#a5683d'),
     'koala':('#b7c1d8','#93a0bd','#616e8f','#f6f8ff','#8d9ab8'),'lion':('#ffd66b','#f2ad3a','#b9761c','#fff8ec','#fff8ec'),'bunny':('#d6c5ff','#b39af0','#7d62c4','#fff8f0','#fff3ee'),'frog':('#7fe36b','#4fbf4d','#2f8f3c','#f6ffdf','#5cc957'),'penguin':('#4b5da8','#34437f','#232f63','#ffffff','#ffb234'),'gecko':('#ffd95e','#f5ab3a','#c97a1c','#fff7e6','#ffc04a'),'chameleon':('#45d8b4','#22a992','#12796c','#fff5cf','#28b39b')}[w]; f,d,l,cr,ft=c
    fl={'penguin':'#c97a1c','owl':'#c97a1c'}.get(w,l)
    if w=='gecko':
        t='M395 500C470 545 560 505 566 430C569 385 552 352 538 335'
        o+=pa('M370 520C470 575 592 530 596 430C598 376 566 336 534 314C530 345 540 380 532 420C522 468 460 480 392 452Z',f,l)+el(566,440,12,15,'#9468e0',r=20)+el(560,390,9,12,'#9468e0',r=-10)+el(520,494,14,10,'#9468e0',r=-35)+el(462,506,10,8,'#9468e0')
    if w=='chameleon':
        q=[(370,500),(400,516),(440,527),(475,531)]+[(506+r*math.cos(t),444+r*math.sin(t)) for t,r in((math.radians(100-i*5),88-.8*i) for i in range(95))]
        n=len(q)
        for col,ex in((l,10),(f,0)):
            for i in range(n-1): o+=pa(f'M{q[i][0]:.1f} {q[i][1]:.1f}L{q[i+1][0]:.1f} {q[i+1][1]:.1f}','none',col,36-22*i/n+ex)
        for i in (22,34,46,58): o+=el(round(q[i][0]),round(q[i][1]),7,7,'#ffcf4a' if i%2 else '#9b7bff')
    if w=='cat': o+=limb('M390 520C470 552 520 500 500 440C484 392 520 356 552 366',f,l,30)+el(552,366,17,17,'#fff8ec',l)
    if w=='dog': o+=limb('M396 510C450 512 492 470 500 412',f,l,30)
    if w=='fox': o+=pa('M376 524C470 584 598 520 590 420C586 372 562 344 540 326C520 356 500 386 494 420C486 462 440 486 388 470Z',f,l)+pa('M540 326C562 344 586 372 590 420Q574 406 562 420Q546 404 530 418Q512 402 494 420C500 386 520 356 540 326Z','#fff6e8',l)
    if w=='lion': o+=limb('M396 516C464 532 512 494 520 430',f,l,20)+pa('M520 446C488 420 500 376 536 352C562 386 562 428 520 446Z','#f08038','#b04f16')
    # legs, body, arms
    for s in(-1,1): o+=el(320+s*54,566,50,25,ft,fl)
    if w=='gecko': o+=''.join(el(320+s*54+x,577,11,10,'#ff9f3a',l,3.5) for s in(-1,1) for x in(-28,0,28))
    if w in('penguin','owl'): o+=''.join(pa(f'M{320+s*54+x} 572v12','none',fl,4) for s in(-1,1) for x in(-14,14))
    if w not in('penguin','owl'):
        af=ft if w=='panda' else f; al='#272b45' if w=='panda' else l; o+=limb('M250 440L204 438' if w=='lion' else 'M232 432Q185 432 152 398',af,al,38)+limb('M408 432Q446 452 452 492',af,al,38)
        for x,y in((140,384),(454,506))[w=='lion':]:
            if w=='gecko': o+=''.join(el(round(x+30*math.cos(math.radians(g))),round(y+30*math.sin(math.radians(g))),11,11,'#ff9f3a',l,3.5) for g in((-150,-105,-60,-15) if x<300 else(20,65,110,155)))
            o+=el(x,y,29,28,ft if w!='gecko' else f,l)
    else: o+=pa('M236 418C190 372 140 350 108 348C96 374 160 456 240 466Z',f,l)+pa('M404 418C450 440 470 500 462 530C436 536 398 500 392 462Z',f,l)+(pa('M140 372Q176 412 226 432M150 398Q184 430 226 446M440 446Q452 480 448 506M424 460Q436 488 436 510','none',d,5) if w=='owl' else '')
    side=''.join(el(320+s*88,y,17,8,m,r=s*20) for s in(-1,1) for y,m in((440,'#ffcf4a'),(478,'#9b7bff'))) if w=='chameleon' else ''
    o+=P.solid(sq(320,468,106,98,2.2),f,d,l,320,468,106,98,el(320,486,74,74,cr)+side)+screen({'penguin':'term','gecko':'term','cat':'term','dog':'heart','bear':'heart','panda':'smile','koala':'smile','fox':'bolt','lion':'crown'}.get(w,'code'),470)
    # neck wear
    if w=='penguin': o+=scarf('#ff6468','#d63f4c','#b52d3e',-1)
    if w=='chameleon': o+=scarf('#ff8a66','#e0603f','#b9482d',1)
    if w=='gecko': o+=pa(sq(320,383,104,19,3),'#ff6468','#b52d3e')+pa('M276 394h88L320 446Z','#ff6468','#b52d3e')
    if w=='dog': o+=pa(sq(320,385,104,17,3),'#ff6468','#b52d3e')+el(320,406,14,14,'#ffd24a','#b9762a',4)
    if w=='fox': o+=scarf('#5b86ff','#355fd6','#27479f',1)
    if w=='koala': o+=pa('M330 392L268 366Q256 390 268 416ZM310 392L372 366Q384 390 372 416Z','#a57fff','#5b3bb8')+el(320,391,15,14,'#8a5ff0','#5b3bb8')
    # head
    hd=lambda inner='',a=188,b=146: P.solid(sq(320,hy+6,a,b,2.35),f,d,l,320,hy+6,a,b,inner)
    def eyes(lo,mid,dx=86,y=234,a=47,b=56): return ''.join(P.eye(320+s*dx,y,a,b,lo,mid) for s in(-1,1))
    def blush(dx=142,y=304): return ''.join(el(320+s*dx,y,23,14,'#ff9db0') for s in(-1,1))
    def muzzle(nose,nl,big=1,cream='#fffaf2',y=300): return ''.join(el(320+s*24*big,y+8,32*big,25*big,cream) for s in(-1,1))+el(320,y-4,22*big,18*big,cream)+pa(f'M320 {y}v14M298 {y+12}Q309 {y+28} 320 {y+14}Q331 {y+28} 342 {y+12}','none',INK,5)+pa(f'M{320-17*big} {y-16*big}Q320 {y-24*big} {320+17*big} {y-16*big}Q{320+14*big} {y-1} 320 {y+3}Q{320-14*big} {y-1} {320-17*big} {y-16*big}Z',nose,nl,4)
    def ears(out,inn): return ''.join(f'<g transform="translate({320 if s>0 else 320} 0) scale({s} 1)">'+pa('M62 128C76 84 112 40 146 24C168 58 178 112 172 168Z',f,l)+pa(out,inn)+'</g>' for s in(-1,1))
    IN='M92 122C104 92 122 68 140 56C152 82 156 116 152 146Z'
    if w=='owl':
        o+=pa('M126 236C116 14 524 14 514 236','none','#c23d38',26)+pa('M126 236C116 14 524 14 514 236','none','#ff7468',16)
        o+=''.join(f'<g transform="translate(320 0) scale({s} 1)">'+pa('M56 116C92 92 132 66 160 34C178 76 178 124 160 164Z',f,l)+'</g>' for s in(-1,1))
        o+=hd(''.join(el(320+s*72,240,88,94,cr) for s in(-1,1)))+eyes('#ffc04a','#e07a1c',74,240,52,60)+blush(140,316)+pa('M298 282Q320 268 342 282Q340 312 320 330Q300 312 298 282Z','#ffb234','#c97a1c')+phones('#ff7468','#c23d38')
        o+=pa('M296 128q12 14 24 0q12 14 24 0M308 148q12 14 24 0','none',d,5)
    if w=='cat':
        o+=ears(IN,'#ffabc0')+antenna(98)+hd(''.join(pa(f'M{x} {y0}V{y}','none',d,11) for x,y0,y in((292,118,140),(320,112,150),(348,118,140))))+eyes('#b9ef62','#3f9e3a',88)+blush(146,300)+muzzle('#ff8fa3','#d2506f')
        o+=''.join(pa(f'M{320+s*88} {y}Q{320+s*140} {y-6+k} {320+s*212} {y-14+k*3}','none',INK,4) for s in(-1,1) for y,k in((306,0),(322,8)))
    if w=='dog':
        o+=antenna(98)+hd(el(408,232,76,86,'#b9713a'))+eyes('#7cc8ff','#2f78d8',88)+blush(146,306)+pa('M303 318Q302 352 320 352Q338 352 337 318Z','#ff7f93','#c9445f',4)+muzzle('#2b2d4a','#1a1c30',1.15,y=298)
        o+=''.join(f'<g transform="translate(320 0) scale({s} 1)">'+pa('M136 124C190 116 224 170 224 236C224 290 196 316 174 300C150 280 164 214 136 124Z','#b9713a','#7d4519')+el(146,132,12,12,'#d5dcec','#8f9abb',4)+'</g>' for s in(-1,1))
    if w=='panda':
        o+=pa('M126 236C116 14 524 14 514 236','none','#2c8f5b',26)+pa('M126 236C116 14 524 14 514 236','none','#62dc9c',16)+''.join(el(320+s*132,112,54,52,ft,'#272b45')+el(320+s*132,116,28,26,'#5a6088') for s in(-1,1))
        o+=hd(''.join(el(320+s*86,238,64,74,ft,r=s*24) for s in(-1,1)))+''.join(el(320+s*82,234,49,56,'#fff') for s in(-1,1))+eyes('#7df0dc','#1f9c8c',82,234,43,50)+blush(144,312)+muzzle('#2b2d4a','#1a1c30',.85,'#f3f5fc')+phones('#62dc9c','#2c8f5b')
    if w=='fox':
        ck=''.join(pa(f'M{320+s*200} 236C{320+s*150} 232 {320+s*110} 268 320 268V400H{320+s*200}Z','#fff6e8') for s in(-1,1))+pa('M320 92C306 116 306 146 320 166C334 146 334 116 320 92Z','#fff6e8')
        o+=ears(IN,'#4a4468')+antenna(98)+hd(ck)+eyes('#ffd057','#d97a18',90,226,45,55)+blush(148,304)+muzzle('#2b2d4a','#1a1c30',1,'#fff6e8')
    if w=='bear':
        o+=''.join(el(320+s*138,122,50,48,f,l)+el(320+s*138,126,27,25,'#ffe0b8') for s in(-1,1))+hd()+eyes('#ffb765','#b5611d',88)+blush(146,304)+muzzle('#2b2d4a','#1a1c30',1.15,'#ffe9cc',298)
        o+=P.solid('M172 142C176 48 464 48 468 142Q320 116 172 142Z','#5b8dff','#3a68dc','#27479f',320,100,148,60)+pa('M320 70V126','none','#3a68dc',5)+pa('M222 134C262 104 420 100 470 138C492 162 470 176 440 168C380 152 300 152 250 164C218 170 208 150 222 134Z','#4a7af2','#27479f')+el(320,68,13,9,'#ffd24a','#b9761c',4)
    if w=='koala':
        o+=''.join(el(320+s*176,168,80,76,f,l)+el(320+s*178,174,50,47,'#ffc6d6') for s in(-1,1))+antenna(98)+hd()+eyes('#c3b2ff','#6d4fe0',90,238,43,52)+blush(142,310)
        o+=el(320,268,28,42,'#2b2d4a','#1a1c30',4)+el(312,248,8,13,'#fff',o=.5)+pa('M300 326Q310 340 320 328Q330 340 340 326','none',INK,5)
    if w=='lion':
        hx=[(320+172*math.sin(2*math.pi*i/14),hy+4+138*-math.cos(2*math.pi*i/14)) for i in range(14)]
        o+=''.join(el(round(x),round(y),50,50,'#f08038','#b04f16') for x,y in hx)+el(320,hy+8,184,152,'#d9672a')
        o+=''.join(el(320+s*112,136,34,33,f,l)+el(320+s*112,139,18,17,'#ffabc0') for s in(-1,1))+P.solid(sq(320,hy+14,164,130,2.3),f,d,l,320,hy+14,164,130)+eyes('#6fe0cc','#1f8f80',76,240,43,52)+blush(122,308)+muzzle('#9a4a2e','#6b2d18',.95,y=304)
        o+=pa('M268 104L258 46L294 70L320 28L346 70L382 46L372 104Q320 92 268 104Z','#ffd84a','#c08a12')+limb('M204 438Q160 434 118 404',f,l,38)+el(104,390,29,28,ft,l)+''.join(el(x,y,7,7,'#ff7a8a') for x,y in((290,86),(350,86)))+el(320,80,8,8,GL)
    if w=='bunny':
        o+=pa('M330 392L268 366Q256 390 268 416ZM310 392L372 366Q384 390 372 416Z','#3fd0ae','#1c8a70')+el(320,391,15,14,'#2bb594','#1c8a70')
        o+=el(236,78,33,82,f,l,r=-10)+el(237,84,16,58,'#ffabc0',r=-10)
        o+=pa('M372 146C366 96 380 50 408 28C446 10 506 34 522 74C528 96 506 104 486 94C462 82 446 80 438 90C432 110 436 130 432 150Z',f,l)+pa('M391 128C388 96 396 68 410 56C420 66 416 100 415 130Z','#ffabc0')+pa('M410 30C420 50 432 70 438 90','none',l,4,.6)
        o+=P.solid(sq(320,hy+12,184,142,2.3),f,d,l,320,hy+12,184,142)
        for s in(-1,1): o+=P.eye(320+s*86,236,48,58,'#ff9ccb','#d8468f')+el(320+s*138,306,23,14,'#ff9db0')
        o+='<rect x="307" y="322" width="26" height="24" rx="6" fill="#fff" stroke="#7d62c4" stroke-width="4"/>'+pa('M320 324v20','none',l,3)
        o+=el(299,308,27,21,'#fffaf5')+el(341,308,27,21,'#fffaf5')+pa('M296 316Q308 332 320 316Q332 332 344 316','none',INK,5)+pa('M306 286Q320 278 334 286Q332 300 320 304Q308 300 306 286Z','#ff7f9b','#d2506f',4)
    if w=='frog':
        o+=pa('M118 236C112 20 528 20 522 236','none','#5b3bb8',26)+pa('M118 236C112 20 528 20 522 236','none','#9a78ff',16)
        for s in(-1,1): o+=el(320+s*106,136,72,70,f,l)
        o+=P.solid(sq(320,248,200,136,2.4),f,d,l,320,248,200,136)
        for s in(-1,1): o+=el(320+s*106,142,68,64,f)+el(320+s*104,140,53,53,'#fff')+P.eye(320+s*100,143,40,43,'#ffc247','#c9701f')
        o+=el(309,222,4,5,l)+el(331,222,4,5,l)+pa('M298 311Q320 340 342 311Z','#ff8197',INK,4)+pa('M214 272Q320 344 426 272','none',INK,7)
        o+=''.join(el(320+s*140,276,23,14,'#ff9db0') for s in(-1,1))+pa('M172 206Q186 186 210 192','none','#fff',10,.0)+phones('#9a78ff','#5b3bb8')
    if w=='penguin':
        face=''.join(el(320+s*62,238,84,90,'#fff') for s in(-1,1))+el(320,318,124,62,'#fff')
        o+=P.solid(sq(320,hy,186,152),f,d,l,320,hy,186,152,face)
        for s in(-1,1): o+=P.eye(320+s*72,244,45,53,'#6fd0ff','#2f7fd6')+el(320+s*118,304,22,13,'#ff9db0')
        o+=pa('M286 288Q320 262 354 288Q344 318 320 320Q296 318 286 288Z','#ffb234','#c97a1c')+pa('M290 290Q320 302 350 290','none','#c97a1c',4)
        o+=P.solid('M156 158C158 34 482 34 484 158Z','#46d6c2','#1fa796','#14786d',320,110,164,80)+''.join(pa(f'M{x} {y}Q{x+(x-320)*.16} 108 {x+(x-320)*.22} 140','none','#1fa796',5,.7) for x,y in((250,84),(296,74),(344,74),(390,84)))
        o+='<rect x="136" y="134" width="368" height="46" rx="23" fill="#2bb5a4" stroke="#14786d" stroke-width="5"/>'+''.join(pa(f'M{x} 146v22','none','#14786d',4,.45) for x in range(172,480,27))+el(320,52,32,30,'#fff','#14786d')
    if w=='gecko':
        sp=[(320,120,17,14),(262,112,12,10),(378,112,12,10),(212,134,11,10),(428,134,11,10),(160,196,12,15),(480,196,12,15),(290,142,8,7),(352,144,8,7)]
        o+=antenna(92)+P.solid(sq(320,hy,196,146,2.4),f,d,l,320,hy,196,146,''.join(el(*q,'#9468e0') for q in sp))
        for s in(-1,1): o+=el(320+s*90,222,63,72,'#fffaf0',l,4)+P.eye(320+s*88,225,51,60,'#ff9a5a','#d2492f')+el(320+s*150,304,23,14,'#ff9db0')
        o+=el(309,270,4,5,l)+el(331,270,4,5,l)+pa('M238 306Q320 362 402 306','none',INK,7)
    if w=='chameleon':
        o+=pa('M212 134C254 96 286 44 330 20C356 52 392 98 428 134Z',f,l)
        o+=P.solid(sq(320,hy+8,176,142,2.4),f,d,l,320,hy+8,176,142,''.join(el(320+s*30,142,8,20,'#9b7bff',r=s*-14)+el(320+s*58,140,8,18,'#ffcf4a',r=s*-20) for s in(-1,1)))
        o+=''.join(el(x,y,14,13,'#ffcf4a','#d69a1f',4) for x,y in((328,24),(324,56),(321,88),(320,120)))
        for s in(-1,1): o+=el(320+s*134,214,80,78,d,l)+el(320+s*132,216,62,61,f)+el(320+s*130,217,52,52,'#fffaf0')+P.eye(320+s*126,219,40,43,'#ffb05a','#d2592f')+el(320+s*96,316,23,13,'#ff9db0')
        o+=el(309,264,4,5,l)+el(331,264,4,5,l)+pa('M256 304Q320 352 384 304','none',INK,7)
    hl={'frog':(168,232,13),'cat':(178,166,22),'dog':(214,142,20),'bunny':(186,168,22),'gecko':(178,150,24),'chameleon':None}.get(w)
    if hl: o+=el(hl[0],hl[1],hl[2],9,'#fff',r=-35,o=.6)
    return f'<defs>{P.defs}</defs>'+(el(320,590,170,17,'#28305c',o=.13) if ground else '')+(f'<g transform="translate(320 590) scale(.95) translate(-320 -590)">{o}</g>' if w=='bunny' else o)
