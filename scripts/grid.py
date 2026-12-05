import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
fp=sys.argv[2]; out=sys.argv[1]; chars=sys.argv[3] if len(sys.argv)>3 else None
f=TTFont(fp); cm=f.getBestCmap()
cs=[chr(c) for c in sorted(cm) if c>32] if not chars else list(chars)
size=int(sys.argv[4]) if len(sys.argv)>4 else 110
ft=ImageFont.truetype(fp,size); cell=int(size*1.5); cols=min(len(cs),16)
rows=(len(cs)+cols-1)//cols
img=Image.new('L',(cols*cell,rows*cell),255); d=ImageDraw.Draw(img)
for i,c in enumerate(cs):
    x=(i%cols)*cell; y=(i//cols)*cell
    d.line([(x,y+int(size*1.05)),(x+cell,y+int(size*1.05))],fill=220)
    d.text((x+10,y+5),c,font=ft,fill=0)
img.save(out)
