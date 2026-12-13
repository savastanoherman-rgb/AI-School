# Focused home screen: the mission button is in the first screen, the dashboard
# starts closed, the today strip and the daily-challenge tile open it, and the
# page stays short. Hebrew and English, 360 and 390 px, dark and light.
import asyncio,json,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
HEB="()=>{const r=[];const w=document.createTreeWalker(document.querySelector('#v-home'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('[data-noi18n],textarea,.hide'))continue;if(/[\\u0590-\\u05FF]/.test(n.nodeValue))r.push(n.nodeValue.trim().slice(0,50))}return r}"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();res=[];ok=True
    for lang in ['he','en']:
      for w in [360,390]:
        for theme,state in [('dark',"{v:4,name:'Noa',seenTut:1,set:{theme:'dark'}}"),('light',"{v:4,name:'Noa',seenTut:1,xp:340,done:{'0-0':1,'0-1':1},set:{theme:'light'}}")]:
          ctx=await b.new_context(viewport={'width':w,'height':760})
          await ctx.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');localStorage.setItem('aimeefes_lang','%s');if(!sessionStorage.getItem('x')){sessionStorage.setItem('x',1);localStorage.setItem('aimeefes_v1',JSON.stringify(%s))}}catch(e){}"%(lang,state))
          pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
          await pg.goto(URL+'#home');await pg.wait_for_timeout(600)
          r={'lang':lang,'w':w,'theme':theme}
          bb=await pg.locator('#contBtn').bounding_box()
          r['mission_in_first_screen']=bool(bb and bb['y']+bb['height']<=760)
          r['dash_closed']=not await pg.evaluate("document.querySelector('#dashMore').open")
          r['height_closed']=await pg.evaluate("document.documentElement.scrollHeight")
          r['overflow']=await pg.evaluate("document.documentElement.scrollWidth>innerWidth")
          await pg.click('#todayStrip [data-td="#week"]');await pg.wait_for_timeout(200)
          r['strip_opens_dash']=await pg.evaluate("document.querySelector('#dashMore').open")
          await pg.evaluate("document.querySelector('#dashMore').open=false");await pg.click('#tlDaily');await pg.wait_for_timeout(500)
          r['daily_tile_opens']=await pg.evaluate("document.querySelector('#dashMore').open&&(()=>{const b=document.querySelector('#dailyBox').getBoundingClientRect();return b.top<innerHeight&&b.bottom>0})()")
          r['hebrew_left']=[x for x in await pg.evaluate(HEB) if x] if lang=='en' else '-'
          r['errors']=errs
          good=r['mission_in_first_screen'] and r['dash_closed'] and r['height_closed']<1700 and not r['overflow'] and r['strip_opens_dash'] and r['daily_tile_opens'] and not errs and (lang=='he' or not r['hebrew_left'])
          ok=ok and good;res.append(r);await ctx.close()
    print(json.dumps(res,ensure_ascii=False));print('PASS' if ok else 'FAIL');await b.close()
asyncio.run(main())
