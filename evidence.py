from PIL import Image,ImageDraw,ImageFont
import io
def font(n):
    for path in ['arial.ttf','DejaVuSans.ttf']:
        try:return ImageFont.truetype(path,n)
        except OSError:pass
    return ImageFont.load_default(size=n)
def overlay(im,g):
    a=im.convert('RGB')
    k=min(2,1300/a.width,1400/a.height)
    a=a.resize((round(k*a.width),round(k*a.height)))
    pen=ImageDraw.Draw(a)
    for i,r in enumerate(g['bars'],1):
        x,y,w,h=[round(k*v) for v in r]
        pen.rectangle((x,y,x+w,y+h),outline='#ff512b',width=3)
        cx,cy=(x+w//2,y+min(h//2,16)) if g['direction']=='vertical' else (x+w-15,y+h//2)
        pen.ellipse((cx-12,cy-12,cx+12,cy+12),fill='#102c39')
        pen.text((cx,cy),str(i),font=font(14),fill='white',anchor='mm')
    return a
def comparison(values,lengths,i,j):
    return 100*(values[j]/values[i]-1),100*(lengths[j]/lengths[i]-1)
def card(vals,lens,i,j,source,sha,unit,g=None):
    pic=Image.new('RGB',(1080,610),'#f5f6f1')
    pen=ImageDraw.Draw(pic)
    ink='#102c39'
    def t(x,y,s,n,color=ink):pen.text((x,y),s,font=font(n),fill=color)
    pen.rectangle((0,0,1080,76),fill=ink)
    t(36,20,'DISTORT    /    Bar comparison',28,'white')
    t(820,24,'Source '+sha[:10],19,'white')
    for row,(arr,color,label) in enumerate(zip([lens,vals],['#c84e2e','#007665'],['Displayed lengths','Values from zero'])):
        change=comparison(vals,lens,i,j)[1-row]
        y=97+row*183
        t(36,y,label,26)
        t(849,y,f'{change:+.1f}%',28,color)
        for k,idx in enumerate([i,j]):
            top=y+51+k*49
            t(36,top,'Bar '+str(idx+1),21)
            end=157+int(628*arr[idx]/max(arr[i],arr[j]))
            pen.rectangle((157,top,end,top+30),fill=color)
            t(end+13,top,f'{arr[idx]:.5g} '+('px' if not row else unit),21)
    t(36,468,source+'   /   Each pair is scaled to its larger bar.',20)
    if g:
        vertical=g['direction']=='vertical'
        def locate(idx):
            x,y,w,h=g['bars'][idx]
            return f"#{idx+1} at "+(f"x={x+w//2}" if vertical else f"y={y+h//2}")
        t(36,504,locate(i)+' px   /   '+locate(j)+' px   ·   Centers from the top left of the original image.',18)
    t(36,536,'Numbering follows the outlined bars only. Some source bars may be skipped.',18)
    t(36,565,'Check the source chart and units before citing. This measures geometry, not viewer perception.',18)
    buf=io.BytesIO()
    pic.save(buf,'PNG')
    return buf.getvalue()
