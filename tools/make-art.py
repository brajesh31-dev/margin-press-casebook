#!/usr/bin/env python3
"""Original, deterministic editorial design illustrations; no external fonts or images."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'src/assets'
W,H=1200,900

def rect(x,y,w,h,fill,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'
def line(x,y,xx,yy,c='#2a2a23',width=1,extra=''):
    return f'<path d="M{x} {y}L{xx} {yy}" stroke="{c}" stroke-width="{width}" fill="none" {extra}/>'
def text(x,y,value,size,fill='#25251f',family='Arial',extra=''):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{fill}" {extra}>{escape(value)}</text>'
def circle(x,y,r,fill,extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def group(c,trans='',extra=''):
    return f'<g transform="{trans}" {extra}>{c}</g>'
def sheet(x,y,w,h,fill,content='',transform=''):
    return group(rect(x,y,w,h,fill,'filter="url(#drop)"')+content,transform)
def frame(bg,title,desc,content):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="art-title art-desc">
<title id="art-title">{escape(title)}</title><desc id="art-desc">{escape(desc)}</desc>
<defs><filter id="drop" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="12" dy="20" stdDeviation="18" flood-color="#151814" flood-opacity=".25"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".71" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter></defs>
{rect(0,0,W,H,bg)}{content}<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".035" style="mix-blend-mode:multiply" pointer-events="none"/>
</svg>'''
def marks(label,ink='#242720'):
    return (line(42,42,72,42,ink)+line(42,42,42,72,ink)+line(1158,42,1128,42,ink)+line(1158,42,1158,72,ink)
            +line(42,858,72,858,ink)+line(42,858,42,828,ink)+text(79,858,label,13,ink,extra='letter-spacing="3"'))
def grid(x,y,w,h,n=6,m=8,c='#817e6b'):
    out=''
    for i in range(n+1):out+=line(x+i*w/n,y,x+i*w/n,y+h,c,1)
    for i in range(m+1):out+=line(x,y+i*h/m,x+w,y+i*h/m,c,1)
    return out

def morrow(stage):
    ink='#242820'; red='#b74731'; paper='#e0d8c4'; bg='#a9a590'
    if stage=='field':
        c=sheet(160,115,380,650,paper,grid(190,150,320,570,4,6)+rect(250,225,185,185,ink)+text(198,685,'FIELD / 01',20,ink,extra='letter-spacing="3"'),'rotate(-6 350 440)')
        c+=sheet(600,145,420,590,'#d3ccbb',text(638,220,'MORROW',48,ink,extra='font-weight="700"')+text(638,278,'Field notes',28,ink,'Georgia')+rect(710,340,225,225,red)+line(638,640,974,640,ink)+text(638,685,'THE FIRST TEST',15,ink,extra='letter-spacing="3"'),'rotate(4 810 440)')
    elif stage=='rules':
        c=sheet(100,125,1000,690,paper,grid(145,176,910,585,12,8,'#b6ae98')+text(157,246,'A grammar for editions',56,ink,'Georgia')+text(157,300,'THREE POSITIONS / TWO INKS',16,ink,extra='letter-spacing="4"'))
        for i,(x,y,r) in enumerate([(178,360,160),(505,390,150),(825,340,170)]):
            c+=rect(x,y,200,285,'#f2e9d6','stroke="#6d6e5e" stroke-width="1"')+rect(x+30,y+35+i*15,r,120,red if i==1 else ink)+text(x+22,y+230,'Edition '+str(i+1),20,ink,'Georgia')+text(x+22,y+257,'M / 0'+str(i+1),12,ink)
    else:
        # A large typographic book, a compact spine and a printed catalogue sheet.
        c=sheet(650,180,390,580,'#e6dec9',text(696,245,'MORROW',30,ink,extra='font-weight="700" letter-spacing="3"')+rect(696,280,300,1,ink)+text(696,330,'A catalogue of',36,ink,'Georgia')+text(696,373,'small ideas.',36,ink,'Georgia')+rect(696,430,122,122,red)+text(696,615,'01    THE LONG MARGIN',15,ink)+text(696,647,'02    QUIET GEOMETRIES',15,ink)+text(696,699,'EDITION INDEX / 2026',13,ink,extra='letter-spacing="2"'),'rotate(8 845 465)')
        book=rect(220,125,420,675,paper,'filter="url(#drop)"')+rect(220,125,22,675,'#b9b099')+rect(240,125,400,8,'#eee6cd')+rect(277,183,304,304,ink)+rect(528,436,53,51,red)+text(277,552,'The long',58,ink,'Georgia')+text(277,619,'margin.',58,ink,'Georgia')+text(278,692,'MORROW EDITIONS',17,ink,extra='font-weight="bold" letter-spacing="3"')+line(276,715,584,715,ink)+text(278,748,'VOLUME 01 / ESSAYS',14,ink)
        c+=group(book,'rotate(-9 430 462)')
        c+=sheet(805,704,260,92,ink,text(826,741,'MORROW',23,paper,extra='font-weight="700" letter-spacing="3"')+text(826,773,'PUBLISHING / 01',11,paper,extra='letter-spacing="3"'),'rotate(-2 935 750)')
    return frame(bg,'Morrow Editions — '+stage,'Original abstract printing and publication design study.',c+marks('MORROW / EDITORIAL SYSTEM'))

def vela(stage):
    bg='#98aea4'; dark='#173c37'; pale='#e9e8d8'; yellow='#dda857'
    if stage=='inventory':
        c=sheet(110,120,980,650,pale,text(150,190,'VELA / FIELD INVENTORY',27,dark,extra='font-weight="700" letter-spacing="3"'))
        for i in range(8):
            x=150+(i%4)*225;y=240+(i//4)*220
            c+=rect(x,y,200,185,'#d0d6c7','stroke="#93a99e"')+circle(x+98,y+70,32+i%3*5,dark if i%2 else yellow)+text(x+17,y+144,'SAMPLE 0'+str(i+1),19,dark)+text(x+17,y+168,'ARCHIVE CARD',10,dark,extra='letter-spacing="2"')
    elif stage=='hierarchy':
        c=sheet(120,115,960,670,pale,text(159,185,'Sample detail',56,dark,'Georgia')+text(159,222,'CLASSIFICATION / REVIEW / NOTES',16,dark,extra='letter-spacing="3"'))
        c+=rect(159,265,355,410,'#c4d3c8')+circle(336,430,112,dark)+circle(336,430,37,yellow)
        c+=rect(550,265,490,70,'#d2d9cf')+text(574,307,'01  Sample label',24,dark)+rect(550,360,490,70,'#d2d9cf')+text(574,402,'02  Review state',24,dark)+rect(550,455,490,145,'#d2d9cf')+text(574,500,'03  Observation note',24,dark)+line(575,535,1000,535,dark)+line(575,565,970,565,dark)
    else:
        desktop=rect(89,118,868,598,'#243f3a','rx="15" filter="url(#drop)"')+rect(106,141,834,558,pale,'rx="7"')+rect(106,141,830,56,dark,'rx="7"')+text(133,177,'VELA FIELDWORK',20,pale,extra='font-weight="700" letter-spacing="2"')+text(725,175,'Archive / Samples',13,pale)+rect(106,197,185,502,'#d1d9cb')
        for i,label in enumerate(['Overview','Sample index','Review log','Settings']):desktop+=text(132,248+i*49,label,18,dark)
        desktop+=text(322,251,'Sample index',36,dark,'Georgia')+text(324,283,'Fictional collection / 08 records',13,dark)
        for i in range(6):
            x=324+(i%3)*195;y=310+(i//3)*176
            desktop+=rect(x,y,177,155,'#d7dfd0','stroke="#a7b8ac"')+circle(x+88,y+54,31,dark if i%2 else yellow)+text(x+13,y+110,'SAMPLE '+str(i+1).zfill(2),17,dark)+text(x+13,y+132,'Collected study',11,dark)
        c=desktop
        phone=rect(837,352,242,457,dark,'rx="32" filter="url(#drop)"')+rect(850,369,216,426,pale,'rx="21"')+text(872,410,'VELA',21,dark,extra='font-weight="700"')+text(872,445,'Record 01',28,dark,'Georgia')+rect(869,465,180,166,'#c0d0c6')+circle(959,548,56,yellow)+text(872,663,'Sample label',18,dark)+line(872,684,1048,684,dark)+text(872,721,'Review notes',15,dark)+rect(870,746,174,27,dark,'rx="3"')+text(925,766,'Review',12,pale)
        c+=group(phone,'rotate(8 958 580)')
    return frame(bg,'Vela Fieldwork — '+stage,'Original fictional interface diagrams and abstract sample graphics.',c+marks('VELA / FIELD INDEX',dark))

def common(stage):
    bg='#d68050'; paper='#f1d4a4'; dark='#36231b'; cream='#f1e5cb'
    if stage=='mark':
        c=sheet(175,120,850,650,paper,text(222,185,'COMMON HOUR / STUDY 01',17,dark,extra='letter-spacing="4"'))
        for i,r in enumerate((92,108,127)):
            x=350+i*260;y=425
            c+=circle(x,y,r,dark if i==1 else '#c55837')+line(x-100,y+r+68,x+100,y+r+68,dark,3)+text(x-62,y+r+110,'FORM / '+str(i+1),15,dark)
    elif stage=='language':
        c=sheet(155,118,890,660,cream,text(197,188,'Common Hour',65,dark,'Georgia')+text(198,230,'A VISUAL VOCABULARY',16,dark,extra='letter-spacing="4"'))
        for i,t in enumerate(['Read together.','Make something.','Stay a while.']):
            y=300+i*142
            c+=line(200,y-18,994,y-18,dark)+circle(230,y+45,16,'#c85738')+text(265,y+65,t,58,dark,'Georgia')
    else:
        poster=rect(205,104,470,690,paper,'filter="url(#drop)"')+circle(440,341,180,'#b84a30')+rect(270,174,340,335,dark,'fill-opacity=".0" stroke="#36231b"')+text(270,195,'COMMON',46,dark,extra='font-weight="900" letter-spacing="2"')+text(270,245,'HOUR',68,dark,extra='font-weight="900"')+text(269,587,'An afternoon',36,dark,'Georgia')+text(269,635,'for making.',42,dark,'Georgia')+line(270,673,615,673,dark,2)+text(270,716,'FICTIONAL PROGRAMME / 01',14,dark,extra='letter-spacing="2"')
        c=group(poster,'rotate(-7 440 449)')
        card=rect(731,260,300,400,dark,'filter="url(#drop)"')+circle(881,386,88,'#c65c37')+text(765,321,'COMMON',29,cream,extra='font-weight="700"')+text(765,354,'HOUR',40,cream,extra='font-weight="700"')+text(765,542,'READ / MAKE / MEET',15,cream)+line(765,564,997,564,cream)+text(765,610,'PROGRAMME CARD',12,cream,extra='letter-spacing="2"')
        c+=group(card,'rotate(9 881 460)')
    return frame(bg,'Common Hour — '+stage,'Original fictional community arts programme poster system.',c+marks('COMMON HOUR / CONCEPT',dark))

def weave(x,y,w,h,color,accent,step=32):
    out=''
    for i in range(0,int(w/step)):
        for j in range(0,int(h/step)):
            xx=x+i*step;yy=y+j*step
            if (i+j)%2:out+=line(xx+2,yy+step/2,xx+step-2,yy+step/2,color,5)
            else:out+=line(xx+step/2,yy+2,xx+step/2,yy+step-2,accent,5)
    return out
def loom(stage):
    bg='#a6a1a7'; dark='#393345'; clay='#b77b66'; paper='#e9e0d7'
    if stage=='threads':
        c=sheet(150,115,900,670,paper,text(194,194,'LOOM HOUSE / STUDY',27,dark,extra='letter-spacing="4"')+weave(205,250,790,422,dark,clay,60))
        c+=text(205,730,'INTERSECT / REPEAT / LEAVE SPACE',15,dark,extra='letter-spacing="3"')
    elif stage=='repeat':
        c=sheet(110,110,980,680,paper,text(155,185,'The repeat',60,dark,'Georgia'))
        for i,(x,st) in enumerate([(155,22),(465,36),(775,48)]):
            c+=rect(x,242,265,420,'#d8c9c5')+weave(x+18,280,229,320,dark,clay,st)+text(x+18,634,'REGISTER 0'+str(i+1),14,dark)
    else:
        c=sheet(190,145,450,620,paper,text(235,217,'LOOM',80,dark,'Georgia')+text(235,294,'HOUSE',80,dark,'Georgia')+line(235,326,594,326,dark)+weave(235,350,360,300,dark,clay,30)+text(235,710,'A MATERIAL ARCHIVE / 01',16,dark,extra='letter-spacing="3"'),'rotate(-8 415 455)')
        for i,(x,y,ang,col) in enumerate([(710,164,9,'#d8b6ab'),(760,425,-3,'#d2cdd2')]):
            body=rect(x,y,320,260,col,'filter="url(#drop)"')+weave(x+24,y+24,272,144,dark,clay,24)+line(x+24,y+182,x+295,y+182,dark)+text(x+24,y+215,'THREAD STUDY / '+str(i+1).zfill(2),18,dark)+text(x+24,y+239,'ILLUSTRATIVE SAMPLE',10,dark,extra='letter-spacing="2"')
            c+=group(body,f'rotate({ang} {x+160} {y+130})')
    return frame(bg,'Loom House — '+stage,'Original abstract weave pattern and material archive identity.',c+marks('LOOM HOUSE / MATERIAL STUDY',dark))

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    for slug,fn,stages in [
        ('morrow-editions',morrow,['field','rules','edition']),('vela-fieldwork',vela,['inventory','hierarchy','interface']),
        ('common-hour',common,['mark','language','programme']),('loom-house',loom,['threads','repeat','archive'])]:
        for stage in stages:
            (OUT/f'{slug}-{stage}.svg').write_text(fn(stage)+'\n',encoding='utf-8')
if __name__=='__main__':main()
