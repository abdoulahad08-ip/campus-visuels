# Dessine les deux courbes (fictives) sur la diapo 2. Usage : python3 -I courbes.py <dossier> <y_fb> <y_tt>
import sys,math
from PIL import Image,ImageDraw,ImageFont
D,yf,yt=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
fo=ImageFont.truetype("outils/fonts/Poppins-Bold.ttf",32)
FORET,OR,CO=(14,42,35),(227,162,59),(255,107,87)
for f,y0,h in ((f"{D}/fb_02.png",yf,190),(f"{D}/tt_02.jpg",yt,260)):
    im=Image.open(f).convert("RGB");S=3
    ov=im.resize((im.width*S,im.height*S));d=ImageDraw.Draw(ov)
    big=ImageFont.truetype("outils/fonts/Poppins-Bold.ttf",32*S)
    for k,(nom,col) in enumerate((("Société X",OR),("Société Y",CO))):
        y=y0+k*(h+24)
        d.rounded_rectangle([84*S,y*S,996*S,(y+h)*S],24*S,fill=FORET)
        d.text((116*S,(y+18)*S),nom,font=big,fill=(244,238,223))
        d.text((964*S,(y+18)*S),"5 000 F",font=big,fill=col,anchor="ra")
        pts=[((116+i*848/120)*S,(y+h*.68+h*.07*(math.sin(i/5)+.6*math.sin(i/2.3+1)))*S) for i in range(121)]
        d.line(pts,fill=col,width=7*S,joint="curve")
    im=ov.resize(im.size,Image.LANCZOS)
    im.save(f,quality=93,optimize=True) if f.endswith("jpg") else im.save(f,optimize=True)
