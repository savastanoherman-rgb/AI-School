import asyncio
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+''
VIEWS=['home','path','path-12','lesson-1-1','lesson-12-2','exam-1','projects','project-memory','lab','arena','progress','exams','rewards','parents','placement','more','texam-A']
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for w in (360,375,390,1280):
      ctx=await b.new_context(viewport={'width':w,'height':800 if w<500 else 900},device_scale_factor=1,is_mobile=w<500,has_touch=w<500)
      await ctx.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');if(window===top&&location.protocol==='file:'){const s={v:4,name:'נועה',seenTut:1,xp:2600,done:{},quiz:{},cunl:{}};for(let c=0;c<17;c++){s.cunl[c]=1;s.quiz[c]=c<8?90:0;for(let l=0;l<3;l++)s.done[c+'-'+l]=1}if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('aimeefes_v1',JSON.stringify(s))}}}catch(e){}")
      pg=await ctx.new_page();errs=[]
      pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'ERR_' not in m.text else None)
      await pg.goto(URL);await pg.wait_for_timeout(400)
      bad=[]
      for v in VIEWS:
        await pg.goto(URL+'#'+v);await pg.wait_for_timeout(350)
        sw=await pg.evaluate("[document.documentElement.scrollWidth,innerWidth,[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.left<-2||r.right>innerWidth+2)&&getComputedStyle(e).position!=='fixed'&&!e.closest('.modal:not(.on),#bgfx,pre,.runner,textarea,.map,.mapw,[style*=overflow],#side,.skip')}).slice(0,3).map(e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().left)+'/'+Math.round(e.getBoundingClientRect().right))]")
        if sw[0]>sw[1] or sw[2]: bad.append((v,sw))
        if w in (360,1280) and v in ('home','path','lesson-12-2','project-memory','arena','rewards','exams','more'):
          await pg.screenshot(path=f'/tmp/m{w}_{v}.png')
        if v=='more':
          await pg.keyboard.press('Escape')
      print(w,'overflow:',bad)
      print(w,'errors:',errs)
      await ctx.close()
    await b.close()
asyncio.run(main())
