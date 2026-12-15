import math,sys,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
F='/usr/share/fonts/opentype/inter/'
def font(w,s):return ImageFont.truetype(F+{'r':'Inter-Regular.otf','m':'Inter-Medium.otf','s':'Inter-SemiBold.otf','b':'Inter-Bold.otf'}[w],s)
TITLE=ImageFont.truetype('/root/.fonts/BodoniModa.ttf',54)
def px(lat,lon,z,x1,y1):
  x=(lon+180)/360*2**z; y=(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**z
  return ((x-x1)*256,(y-y1)*256)
W,H=1080,1350
SAND=(246,231,200);SEA=(12,52,70);GOLD=(232,184,96)
def render(cfg,out):
  src=Image.open(cfg['img']).convert('RGB')
  cx0,cy0,cx1,cy1=cfg['crop'];s=W/(cx1-cx0)
  im=src.crop(cfg['crop']).resize((W,H),Image.LANCZOS)
  im=ImageEnhance.Color(im).enhance(1.15);im=ImageEnhance.Contrast(im).enhance(1.05)
  T=lambda p:((p[0]-cx0)*s,(p[1]-cy0)*s)
  ov=Image.new('RGBA',(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
  for y in range(cfg.get('topgrad',260)):od.line([(0,y),(W,y)],fill=(6,30,42,int(215*(1-y/cfg.get('topgrad',260))**1.3)))
  bg=cfg.get('botgrad',120)
  for y in range(bg):od.line([(0,H-y),(W,H-y)],fill=(6,30,42,int(cfg.get('botalpha',150)*(1-y/bg)**1.2)))
  im=Image.alpha_composite(im.convert('RGBA'),ov);d=ImageDraw.Draw(im)
  # title
  if cfg.get('tbottom'):
    d.text((W-44,H-250),cfg['title'],font=TITLE,fill='white',anchor='ra');d.text((W-44,H-172),cfg['sub'],font=font('m',27),fill=SAND,anchor='ra')
  elif cfg.get('tright'):
    d.text((W-50,48),cfg['title'],font=TITLE,fill='white',anchor='ra');d.text((W-50,128),cfg['sub'],font=font('m',27),fill=SAND,anchor='ra')
  else:
    d.text((56,48),cfg['title'],font=TITLE,fill='white');d.text((58,128),cfg['sub'],font=font('m',27),fill=SAND)
  ly0=cfg.get('legy',178);TEAL=(0,128,140)
  a=cfg.get('legx',58)
  d.ellipse((a,ly0+4,a+20,ly0+24),fill='white',outline=TEAL,width=4);d.text((a+30,ly0),'Praias',font=font('s',21),fill='white')
  d.ellipse((a+122,ly0+4,a+142,ly0+24),fill=GOLD,outline=(120,80,20),width=2);d.text((a+152,ly0),'Empreendimentos',font=font('s',21),fill='white')
  if cfg.get('leg3'):
    d.ellipse((a+342,ly0+4,a+362,ly0+24),fill='white',outline=(200,70,40),width=4);d.text((a+372,ly0),'Atrações',font=font('s',21),fill='white')
  # beaches
  pts={}
  TEAL=(0,128,140)
  for b in cfg['beaches']:
    p=T(b['p']);pts[b['n']]=p
    x,y=p;r=10
    d.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=(255,255,255,120));d.ellipse((x-r,y-r,x+r,y+r),fill='white',outline=(tuple(b['fill']) if 'fill' in b else TEAL),width=4)
    f=font('b',b.get('fs',23));tw=d.textlength(b['n'],font=f);side=b.get('side','R')
    FILL=tuple(b['fill']) if 'fill' in b else TEAL
    lx=x-22-tw-26 if side=='L' else x+22
    ly=y-19+b.get('dy',0)
    if lx+tw+26>W-12:lx=W-12-tw-26;ly=y+18
    hh=b.get('fs',23)+15
    d.rounded_rectangle((lx,ly,lx+tw+26,ly+hh),radius=hh//2,fill=FILL+(240,),outline='white',width=2)
    d.text((lx+13,ly+(hh-b.get('fs',23))//2-3),b['n'],font=f,fill='white')
    if b.get('note'):
      fn=font('m',17)
      d.text((lx+13,ly+42),b['note'],font=fn,fill='white',stroke_width=3,stroke_fill=(6,30,42))
  for lm in cfg.get('landmarks',[]):
    x,y=T(lm['p']);f=font('s',19);tw=d.textlength(lm['n'],font=f)
    d.rectangle((x-5,y-5,x+5,y+5),fill=(240,240,240),outline=(60,60,60),width=2)
    lx=x+12 if lm.get('side','R')=='R' else x-12-tw-20
    d.rounded_rectangle((lx,y-15,lx+tw+20,y+15),radius=6,fill=(40,48,55,220))
    d.text((lx+10,y-11),lm['n'],font=f,fill='white')
  # projects
  for c in cfg['cards']:
    x,y=c['xy'];fN=font('b',24);fC=font('r',17)
    if 'list' in c:
      fH=font('s',17);fL=font('s',21);items=c['list']
      w=max([d.textlength(c['head'],font=fH)]+[d.textlength('• '+i,font=fL) for i in items])+36;h=14+26+len(items)*28+12
    else:
      lines=c['names'];w=max([d.textlength(n,font=fN) for n,_ in lines]+[d.textlength(co,font=fC) for _,co in lines])+36
      h=16+sum(30+(22 if co else 0)+6 for _,co in lines)+6
    tgt=T(c['p']) if 'p' in c else pts[c['to']]
    if 'p' in c:
      r=9;d.ellipse((tgt[0]-r-4,tgt[1]-r-4,tgt[0]+r+4,tgt[1]+r+4),fill=(255,255,255,200));d.ellipse((tgt[0]-r,tgt[1]-r,tgt[0]+r,tgt[1]+r),fill=GOLD,outline=(120,80,20),width=2)
    ax=x if tgt[0]<x else x+w;ay=y+c.get('ay',h/2)
    # arrow
    d.line([(ax,ay),(tgt[0]+(14 if tgt[0]<x else -14),tgt[1])],fill=GOLD,width=4)
    ang=math.atan2(tgt[1]-ay,tgt[0]-ax);hx,hy=tgt[0]-14*math.cos(ang),tgt[1]-14*math.sin(ang)
    d.polygon([(hx,hy),(hx-22*math.cos(ang-0.42),hy-22*math.sin(ang-0.42)),(hx-22*math.cos(ang+0.42),hy-22*math.sin(ang+0.42))],fill=GOLD)
    d.rounded_rectangle((x,y,x+w,y+h),radius=16,fill=(255,250,240,245),outline=GOLD,width=3)
    yy=y+14
    if 'list' in c:
      d.text((x+18,yy),c['head'].upper(),font=fH,fill=(150,110,40));yy+=28
      for i in items:d.text((x+18,yy),'• '+i,font=fL,fill=SEA);yy+=28
      continue
    for n,co in lines:
      d.text((x+18,yy),n,font=fN,fill=SEA);yy+=30
      if co:d.text((x+18,yy),co,font=fC,fill=(90,100,105));yy+=22
      yy+=6
  for t in cfg.get('texts',[]):
    d.text(t['xy'],t['t'],font=font(t.get('w','m'),t.get('s',20)),fill=tuple(t['c']) if 'c' in t else 'white',stroke_width=t.get('st',3),stroke_fill=(6,30,42),anchor=t.get('a','la'))
  # footer
  d.text((W-40,H-84),cfg['foot1'],font=font('s',22),fill='white',anchor='ra',stroke_width=2,stroke_fill=(6,30,42))
  d.text((W-40,H-52),cfg['foot2'],font=font('r',18),fill=SAND,anchor='ra',stroke_width=2,stroke_fill=(6,30,42))
  im.convert('RGB').save(out,quality=92)
if __name__=='__main__':
  cfg=json.load(open(sys.argv[1]));render(cfg,sys.argv[2])
