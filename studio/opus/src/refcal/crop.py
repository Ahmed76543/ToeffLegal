"""Zoomed crop of a reference frame with full-resolution pixel ticks.
usage: python crop.py OUT.png FRAME x0 y0 x1 y1 [zoom=3] [colour=Midnight_Cyan] [grid=50] [gamma=1.0]
FRAME 1..36 = 360-degree series. 5=right side, 14=rear, 23=left side, 32=front. Sxx = Studio image xx (not calibrated)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
REF=Path(__file__).resolve().parents[2]/'references/yamaha_press'
def path(fr,c='Midnight_Cyan'):
    return REF/(f'2024-Yamaha-MT09-EU-{c}-Studio-{int(fr[1:]):03d}-03.jpg' if str(fr).startswith('S') else f'2024-Yamaha-MT09-EU-{c}-360-Degrees-{int(fr):03d}-03.jpg')
def crop(out,fr,x0,y0,x1,y1,z=3,c='Midnight_Cyan',grid=50,gamma=1.0):
    im=Image.open(path(fr,c)).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS)
    if gamma!=1: im=im.point(lambda v:int(255*(v/255)**(1/gamma)))
    d=ImageDraw.Draw(im,'RGBA')
    for x in range(-(-x0//grid)*grid,x1,grid):
        d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(255,0,0,70)); d.text(((x-x0)*z+2,1),str(x),fill=(220,0,0))
    for y in range(-(-y0//grid)*grid,y1,grid):
        d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(255,0,0,70)); d.text((2,(y-y0)*z+1),str(y),fill=(220,0,0))
    im.save(out)
if __name__=='__main__':
    a=sys.argv; crop(a[1],a[2],*map(int,a[3:7]),z=float(a[7]) if len(a)>7 else 3,c=a[8] if len(a)>8 else 'Midnight_Cyan',grid=int(a[9]) if len(a)>9 else 50,gamma=float(a[10]) if len(a)>10 else 1)
