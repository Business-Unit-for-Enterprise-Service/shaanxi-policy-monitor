"""Original ink drawing for the east side of the landing page. No remote assets."""
import random, math
R=random.Random(628)
def skyline():
    R.seed(628)
    out=['''<svg class="scene" aria-hidden="true" viewBox="0 0 960 430" xmlns="http://www.w3.org/2000/svg">
    <defs>
    <linearGradient id="glow" x2="0" y2="1"><stop stop-color="#ffbc79"/><stop offset="1" stop-color="#ffedbd"/></linearGradient>
    <linearGradient id="stone" x2="0" y2="1"><stop stop-color="#80b5f5"/><stop offset="1" stop-color="#e1f4ff"/></linearGradient>
    <linearGradient id="tile" x2="0" y2="1"><stop stop-color="#92c9ff"/><stop offset="1" stop-color="#417fe1"/></linearGradient>
    <linearGradient id="glass" x2=".1" y2="1"><stop stop-color="#88b8f4"/><stop offset="1" stop-color="#e1f7ff"/></linearGradient>
    <linearGradient id="air" x2="0" y2="1"><stop stop-color="#e5f6ff" stop-opacity="0"/><stop offset=".5" stop-color="#edf8ff" stop-opacity=".75"/><stop offset="1" stop-color="#e9f5ff"/></linearGradient>
    <pattern id="brick" width="12" height="6" patternUnits="userSpaceOnUse"><path d="M0 0H12M0 3H12M3 0V3M9 3V6" fill="none" stroke="#4982d9" stroke-width=".45"/></pattern>
    <pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><rect x="1" y="1" width="3" height="2.5" fill="#4e92df"/></pattern>
    </defs>''']
    a=out.append
    def path(d,fill='none',stroke='none',w=1,at=''):
        a(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {at}/>')
    def rect(x,y,w,h,f,s='none',b=1):
        a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{s}" stroke-width="{b}"/>')
    def dot(x,y,r,f):
        a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>')
    def group(s):
        a('<g '+s+'>')
    def end():a('</g>')
    blue='#2861bc'
    pale='#d7edff'
    edge='#458add'
    dot(632,155,91,'url(#glow)')
    for x,y,z in [(734,87,1),(399,144,.7),(160,240,.59),(508,180,1.3),(792,112,.42),(275,121,.34),(288,207,.78)]:
        group(f'transform="translate({x} {y}) scale({z})" opacity=".85"')
        path('M-84 0H-62Q-52 -7 -34 -6Q-15 -25 5 -15Q21 -39 42 -37Q75 -37 84 -12Q111 -18 119 -6Q141 -7 148 0Z','#fff')
        path('M-114 6H-70M-60 6H14M50 11H117M142 4H179','none','#fff',1.6)
        end()
    for x,y,z in [(338,94,.83),(375,75,1.05),(391,106,.55),(810,60,.65),(280,166,.53)]:
        path('M-10 -3Q-6 -4 0 0Q4 -6 11 -6Q4 -4 0 3Q-4 -1 -10 -3','#497bc6',at=f'transform="translate({x} {y}) scale({z}) rotate(-8)"')
    for j,c in enumerate(('#c1dff9','#a5cef8','#8ab7f0')):
        y=270+33*j
        d=f'M-45 {y}'
        for x in range(-40,990,6):
            t=y-47*math.cos(x/101+j*2)-20*math.sin(x/24+j)-10*math.cos(x/11)+R.randrange(-5,6)
            d+=f'L{x} {int(t)}'
        path(d+'V430H-45Z',c)
        rect(-20,y-56,1000,145,'url(#air)')
    for back in (True,False):
        x=48
        group('opacity=".38"' if back else 'opacity=".75"')
        while x<975:
            w=R.randint(12,33) if back else R.randint(15,49)
            h=int(R.randint(32,119)*(1 if back else .72))
            if not back and 200<x<250:h=126
            if not back and 680<x<730:h=172
            if not back and 730<x<790:h=142
            y=356-h
            path(f'M{x} 356V{y}l{w} -8V356','#a5caf8',edge)
            rect(x+1,y+2,w*.65,h,'url(#glass)')
            rect(x+1,y+2,w*.65,h,'url(#dots)' if w%3 else '#acd5ff')
            if w%3==0 or h>135:
                for i in range(3,int(w*.7),4):
                    rect(i+x,y-1,1.6,h,pale)
            rect(x+int(w*.68),y-3,int(w*.32),h+4,'#71a7ed')
            for i in range(y,354,6): rect(x+int(w*.67),i,int(w*.32),1,'#aedfff')
            if h>95:path(f'M{x+w//2} {y-3}v-17',stroke=edge)
            x+=w+R.randrange(1,9)
        end()
    # Big Wild Goose Pagoda, tapering brick stories
    group('transform="translate(306 333) scale(.88)"')
    for i in range(7):
        w=37-i*3
        y=-42-24*i
        path(f'M{-w} {y+42}l2 -42h{2*w-4}l2 42Z','#c9e7ff',edge)
        rect(-w+1,y,2*w-2,31,'url(#brick)')
        rect(w*.46,y,w*.53,30,'#77adf1')
        path(f'M{-w-3} {y+4}h{2*w+6}l3 -4h{-2*w-12}Z','#578fdf',edge)
        rect(-w-3,y-4,w*2+6,4,pale,edge)
        for k in range(5): rect(round(-w+3+k*w*.31),y+4,1.55,18,'#77a2e6')
        path(f'M-13 {y+21}v-8a4 4 0 0 1 8 0v8Z',blue)
    path('M-22 -191H22L6 -204H-6Z M-3 -204H3V-215H-3Z','#548ed8',edge)
    dot(0,-218,3,edge)
    end()
    rect(-20,289,1000,83,'url(#air)')
    # City walls and their merlons
    def wall(x,T,w):
        rect(x,T,w,63,'url(#stone)',edge)
        rect(x,T,w,63,'url(#brick)')
        for p in range(x,x+w,13):
            rect(p,T-8,9,8,'#8fbcf3',edge)
            rect(p+2,T-6,5,4,'#f4fcff')
        rect(x,T+1,w,3,pale,edge)
    wall(73,356,890)
    def tree(x,y,s,c):
        group(f'transform="translate({x} {y}) scale({s})"')
        for _ in range(15):dot(R.randrange(-13,14),R.randrange(-18,0),R.randint(4,11),c)
        path('M0 6V-13M0 0L12 -16M0 -1L-11 -13',stroke='#e5f2ff',w=.8)
        end()
    for x in range(60,1020,16):tree(x,R.randrange(332,354),R.randint(6,15)/10,R.choice(('#a2ccff','#83b0ed','#679ee7')))
    # Bell Tower. The two visible sides meet at the near corner.
    group('transform="translate(526 0)" stroke-linejoin="round"')
    dark='#1f55aa'
    path('M-131 404L-122 319L56 310L120 322L129 404Z','url(#stone)',blue,1.6)
    path('M56 310L120 322L129 404H65Z','#649ae5')
    path('M-131 404L-122 319L56 310L120 322L129 404Z','url(#brick)')
    for x,y,w in [(-34,404,48),(92,405,25)]:
        path(f'M{x-w/2} {y}v-30a{w/2} 23 0 0 1 {w} 0v30',dark,pale,4)
    def storey(y,w,h,n):
        group(f'transform="translate(0 {y})"')
        rect(-w,0,w*2,h,'#83b4f5',blue)
        dx=2*w/n
        for j in range(n):
            x=-w+j*dx
            rect(x+2,5,dx-4,h-7,'#d6f0ff' if j<n*.72 else '#80b0ea',blue,1)
            for b in (1,2,3,4):rect(x+dx*b/5,5,1,h-7,edge)
            for u in range(7,h-1,5):rect(x+2,u,dx-4,1,edge)
            rect(x-2,3,4,h-2,dark)
            dot(x,7,1.5,'#ffda8a')
        rect(-w-4,0,w*2+8,5,dark)
        for k in range(-w-4,w+6,8):rect(k,3,5,3,pale,blue)
        rect(-w-2,h-3,w*2+4,3,blue)
        end()
    def roof(y,w,t,h):
        group(f'transform="translate(0 {y})"')
        slope=f'M{-w} -26Q{-w+23} -13 {-t} {-h}H{t}Q{w-23} -13 {w} -26'
        edgePath=f'Q{w-18} -7 {w-34} -3Q10 3 {-w+34} -3Q{-w+18} -7 {-w} -26'
        path(slope+edgePath,'url(#tile)',blue,2)
        for a in range(-w+12,w-11,4):
            f=a/w
            path(f'M{round(f*t)} {-h}Q{a*.68} -14 {a} {-int(21*f**10)-2}',stroke='#cde9ff',w=1)
        path(f'M{t-6} {-h}L{w-45} -4L{w-32} -5L{t} {-h}Z',blue)
        path(slope,stroke=dark,w=3)
        path(f'M{w} -26'+edgePath,stroke=dark,w=5)
        path(f'M{w} -29'+edgePath,stroke='#c9f0ff',w=1.65)
        for s in (-1,1):
            path(f'M{s*w} -25l{s*4} -11l{-s*7} 4l{-s*2} -6l{-s*2} 11Z',dark)
            path(f'M{s*(w-7)} -18v10',stroke=blue)
            dot(s*(w-7),-7,2,'#e9914b')
        end()
    def rail(w,y):
        rect(-w,y+1,w*2,6,dark)
        rect(-w,y-3,w*2,4,'#99d2ff',dark)
        rect(-w,y-12,w*2,3,pale,blue)
        for x in range(-w,w+1,7):
            rect(x,y-13,2,11,pale,blue,.8)
            dot(x+1,y-14,1.6,pale)
    storey(274,94,39,9)
    rail(126,314)
    storey(210,82,37,8)
    roof(275,145,79,39)
    rail(100,231)
    storey(145,77,46,7)
    roof(208,136,76,39)
    rail(92,168)
    roof(146,127,8,70)
    path('M-12 76H12L5 70L7 63L2 54L0 34L-2 54L-7 63L-5 70Z','#ffbc66',blue,1.2)
    dot(0,56,4,'#ffd78b')
    rect(-7,65,14,3,blue)
    end()
    for x in [155,170,214,236,320,350,362,376,670,684,705,724,758,800,856,886,913]:
        tree(x,R.randrange(374,392),R.randrange(8,21)/10,R.choice(('#3e7bc9','#568ee3','#81b9f6','#85b4f7')))
    # The mist hides the boundaries where the illustration meets the page.
    rect(-30,344,1000,87,'url(#air)')
    for x,y,w in [(244,359,154),(312,332,172),(714,306,205),(651,375,188),(226,281,109),(391,385,134),(809,191,87)]:
        path(f'M{x-w//2} {y}h{w}m{-w*.75} 6h{w//2}',stroke='white',w=1.8,at='opacity=".82"')
    a('</svg>')
    return ''.join(out)
