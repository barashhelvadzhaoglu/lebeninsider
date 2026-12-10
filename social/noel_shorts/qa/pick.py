import json,sys,os
from PIL import Image,ImageOps,ImageDraw
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except: pass
src,js,daypfx,n,out=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5]
R=json.load(open(js))
it=[(f,v) for f,v in R.items() if v['dt'].startswith(daypfx) and v['sharp']>600 and 50<v['bright']<215 and min(v['w'],v['h'])>=1000]
it.sort(key=lambda x:x[1]['dt'])
ham=lambda a,b:sum(x!=y for x,y in zip(a,b))
keep=[]
for f,v in it:
    if any(ham(v['hash'],k[1]['hash'])<12 for k in keep[-15:]): continue
    keep.append((f,v))
# spread evenly in time, best sharp in each bucket
B=max(1,len(keep)//n); sel=[]
for i in range(0,len(keep),B):
    grp=keep[i:i+B]; sel.append(max(grp,key=lambda x:x[1]['sharp']))
sel=sel[:n]
W=6; th=260; sheet=Image.new('RGB',(W*th,((len(sel)+W-1)//W)*(th+30)),'white'); d=ImageDraw.Draw(sheet)
for i,(f,v) in enumerate(sel):
    im=ImageOps.exif_transpose(Image.open(os.path.join(src,f))); im.draft('RGB',(600,600)); im=im.convert('RGB'); im.thumbnail((th,th))
    x=(i%W)*th; y=(i//W)*(th+30); sheet.paste(im,(x,y)); d.text((x+4,y+th+4),f"{i}:{f[:14]}",fill='black')
sheet.save(out,quality=80); print(len(it),len(keep),len(sel)); json.dump([f for f,_ in sel],open(out+'.json','w'))
