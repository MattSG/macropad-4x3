"""Difficulty emblems for the silkscreen. The caller supplies p (pcbnew), V and mm."""
import math
def emblem(board,layer,cx,cy,s,level):
    """Original line-art difficulty badges. level 0..3; s = half the shield width in mm."""
    def ps(pts):
        q=p.SHAPE_POLY_SET(); q.NewOutline()
        for x,y in pts: q.Append(V(cx+x*s,cy+y*s))
        return q
    def grow(q,d):
        q=p.SHAPE_POLY_SET(q); q.Inflate(mm(d),p.CORNER_STRATEGY_ROUND_ALL_CORNERS,mm(.005)); return q
    def sword(x0,y0,a):
        L=[(0,.07),(.42,.07),(.42,.3),(.54,.3),(.54,.12),(3.75,.12),(4.05,0)]
        L=L+[(u,-w) for u,w in reversed(L[:-1])]
        return ps([(x0+u*math.cos(a)-w*math.sin(a),y0+u*math.sin(a)+w*math.cos(a)) for u,w in L])
    half=[(0,-1.12),(.5,-.98),(1,-1.12),(1.02,.05),(.72,.75),(0,1.32)]
    shield=ps(half+[(-x,y) for x,y in reversed(half[1:-1])])
    ring=p.SHAPE_POLY_SET(shield); ring.BooleanSubtract(grow(shield,-max(.17,.1*s)))
    a=math.atan2(-2.9,2.8); cross=sword(-1.4,1.5,a); cross.BooleanAdd(sword(1.4,1.5,math.pi-a))
    art=p.SHAPE_POLY_SET(ring)
    if level==1: art.BooleanAdd(grow(ps([(-.09,-.72),(0,-.86),(.09,-.72),(.09,.28),(.36,.28),(.36,.42),(.08,.42),(.08,.85),(-.08,.85),(-.08,.42),(-.36,.42),(-.36,.28),(-.09,.28)]),.02))
    if level==2: art.BooleanSubtract(grow(cross,.18)); art.BooleanAdd(cross)
    if level==3:
        cross.BooleanSubtract(grow(shield,.18)); art.BooleanAdd(cross)
        T=[math.radians(q) for q in range(200,341,10)]
        R=[(.6*math.cos(t),-.2+.6*math.sin(t)) for t in T]
        skull=ps(R+[(.6,.12),(.5,.32),(.33,.38),(.3,.74),(-.3,.74),(-.33,.38),(-.5,.32),(-.6,.12)])
        for g in (-1,1): skull.BooleanSubtract(ps([(g*.11,.03),(g*.45,-.14),(g*.46,.13),(g*.2,.2)]))
        skull.BooleanSubtract(ps([(0,.2),(-.09,.38),(.09,.38)]))
        if s>3:
            for x in (-.15,0,.15): skull.BooleanSubtract(ps([(x-.025,.52),(x+.025,.52),(x+.025,.8),(x-.025,.8)]))
        art.BooleanAdd(skull)
    art.Fracture()
    for i in range(art.OutlineCount()):
        o=art.Outline(i); g=p.PCB_SHAPE(board,p.SHAPE_T_POLY); g.SetLayer(layer); g.SetWidth(0); g.SetFilled(True)
        g.SetPolyPoints([o.CPoint(k) for k in range(o.PointCount())]); board.Add(g)
