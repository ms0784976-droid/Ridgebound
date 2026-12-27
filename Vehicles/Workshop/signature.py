"""Luxury slat, dune grille and split mountain guard modules."""
from common import *
def head(P,L,eye,w,h,b):
    if J==6:
        for z in seq(.33,.868,7):
            L('Piano lamella',[(0,z),(.5,z)],'Satin',.015,-.023)
            L('Polished edge',[(0,z+.009),(.495,z+.009)],'Alloy',.004,-.008)
            for u in seq(.031,.455,7):L('Pier',[(u,z+.014),(u+.021,z+.05)],'Gunmetal',.005,-.021)
        for x,r in ((.653,.091),(.838,.072)):
            eye(x,.754,r,r*1.21)
            tube('Crystal sickle',[P(x+r*cos(t),.754+1.21*r*sin(t),-.006) for t in seq(.336,5.97,35)],.008,'Optic')
        L('Blade',[(.545,.891),(.935,.891),(.909,.683),(.855,.638)],'Optic',.009,-.007)
        L('Turn',[(.551,.616),(.716,.616)],'Signal',.005,-.009)
    if J==7:
        for z in seq(.405,.845,4):
            L('Bridge',[(0,z),(.416,z),(.448,z+.021)],'Alloy',.027,-.007)
            L('Blade',[(0,z-.022),(.41,z-.022)],'Satin',.011,.013)
        for u in (.556,.702,.841):eye(u,.738,.059,.064,.36)
        L('Optics',[(.517,.87),(.922,.88),(.901,.796),(.865,.786)],'Optic',.013,-.009)
        L('Jewel',[(.551,.567),(.882,.567),(.928,.66)],'Optic',.009,-.007)
        for j in range(6):L('Amber',[(.558+.049*j,.617),(.583+.049*j,.617)],'Signal',.007,-.021)
    if J==8:
        for j,z in enumerate(seq(.422,.845,6)):
            for x in seq(.028,.484,8):
                u=x+.018*(j%2)
                tube('Honeycomb',[P(u+.034*cos(t),z+.04*sin(t),-.022) for t in seq(0,2*pi,6)[:-1]],.004,'Gunmetal',5,True)
        for x in (.648,.829):eye(x,.731,.078,.099,.58)
        L('Led rail',[(.583,.854),(.902,.851),(.932,.71)],'Optic',.013,-.004)
        L('Signature',[(.591,.685),(.67,.61),(.932,.61)],'Optic',.014,-.008)
        L('Signal',[(.75,.579),(.918,.579)],'Signal',.006,-.009)
    L('Hex surround',[(0,h),(.835*w,h),(w,h-.08),(w,b+.08),(.86*w,b),(0,b)],'Alloy' if J!=8 else 'Satin',.026 if J==8 else .014,.008)
def tail(P,L,a,b,h):
    for z in (b+.042,h-.046):
        L('Rear diode',[(a+.037,z),(.925,z)],'Red',.014,-.01)
    if J==6:
        for x in seq(.518,.907,5):
            L('Cell',[(x,.723),(x+.034,.737)],'Red',.014,-.022)
        L('Hatch accent',[(0,.615),(.432,.615),(.6,.576)],'Alloy',.009,.01)
    elif J==7:
        for x in (.7,.759,.817,.878):L('Panel',[(x,.614),(x,.833)],'Red',.018,-.016)
        L('Chrome',[(0,.648),(.555,.648),(.647,.57)],'Alloy',.014,.006)
        L('Reverse',[(.691,.579),(.913,.579)],'Optic',.009,-.006)
    else:
        for x in (.61,.69,.77,.85):
            L('Prism',[(x,.697),(x+.05,.759),(x,.82)],'Red',.011,-.01)
        L('Reflector',[(.61,.654),(.929,.654)],'Optic',.008,-.008)
def tailoring(A):
    for s in [-1,1]:
        for i in range(3):
            x=.70+i*.065
            tube('Wing port',[A.side(x+.025*t,A.belt(x)-.304+t*.235,s,.008) for t in seq(0,1,12)],.026,'Satin')
            tube('Edge',[A.side(x+.025*t,A.belt(x)-.294+t*.213,s,.034) for t in seq(0,1,12)],.003,'Alloy')
        box('Step',(0,s*(car.sw-.019),.384),(2*H-1.16,.171,.06),'Gunmetal',.018)
        for j in range(3):
            tube('Traction',[(x,s*(car.sw+.01+j*.023),.414) for x in (-H+.609,H-.609)],.006,'Seal')
        if J==6:
            for t in (.08,.915):tube('Glass black',[A.cab(u,t,s,.011) for u in seq(.016,.991,55)],.016,'Piano')
            tube('Lower door blade',[A.side(x,.513+.035*x,s,.016) for x in seq(-H+.592,H-.599,38)],.008,'Alloy')
        if J==7:
            for j in range(5):
                tube('C post detail',[A.cab(.036+j*.015,t,s,.013) for t in seq(.152,.261,4)],.006,'Satin')
        if J==8:
            for c in [-H,H]:
                points=[A.arch(c,t) for t in seq(0,pi,50)]
                grid('Overfender',[[A.side(x+.078*cos(t)*p,z+.078*sin(t)*p,s,d) for p,d in [(0,.017),(.32,.022),(.96,.013),(1,-.002)]] for t,(x,z) in zip(seq(0,pi,50),points)],'Satin',(0,s,0))
            box('Guard',(F+.032,s*.632,.526),(.172,.491,.157),'Satin',.044)
            box('Fog bezel',(F+.122,s*.621,.536),(.016,.212,.067),'Piano',.007)
            for i in range(3):box('Fog optic',(F+.132,s*(.56+.063*i),.536),(.008,.037,.022),'Optic',.0021)
    if J==8:
        for u in (.167,.814):
            x,_,z=A.roof(u,0)
            box('Crossbar',(x,0,z+.081),(.069,1.568,.049),'Satin',.012)
            for s in (-1,1):
                q,y,t=A.roof(u,s*.89)
                cylinder('Foot',(q,y,t),(x,y,z+.085),.038,'Satin')
        for y in (-.668,.668):tube('Rail',[(-1.85,y,1.949),(-1.775,y,2.034),(.054,y,2.034),(.15,y,1.918)],.018,'Gunmetal')
        for x in seq(-1.75,.036,9):box('Roof slat',(x,0,1.982),(.091,1.349,.028),'Satin',.006)
        tube('Raised intake',[(.874,-.927,1.062),(.833,-1.035,1.242),(.479,-.831,1.799),(.436,-.787,1.918)],.061,'Satin',22)
        box('Cyclone cap',(.466,-.787,1.937),(.212,.15,.091),'Gunmetal',.031)
        for i in range(4):box('Slit',(.575,-.787,1.918+.012*i),(.006,.116,.005),'Shadow')

