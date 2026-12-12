# v5.2: Planet Tools (star 17). Opens the 3 lessons in Hebrew and English at 375px,
# uses every lab (tool compass, words/image/sounds, agent), and checks: no page errors,
# no horizontal scroll, and no Hebrew left in English mode.
import asyncio,json,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
HEB="(()=>{const r=[];const w=document.createTreeWalker(document.querySelector('#lessonBox'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentNode;if(/[\\u0590-\\u05FF]/.test(n.nodeValue)&&!p.closest('[data-noi18n],textarea')&&getComputedStyle(p).display!=='none')r.push(n.nodeValue.trim().slice(0,60))}return r})()"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();res={};ok=True
    for lang in ['he','en']:
      ctx=await b.new_context(viewport={'width':375,'height':800})
      await ctx.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');localStorage.setItem('aimeefes_lang','%s');if(!sessionStorage.getItem('sd')){sessionStorage.setItem('sd',1);localStorage.setItem('aimeefes_v1',JSON.stringify({v:4,name:'Noa',seenTut:1,cunl:{17:1}}))}}catch(e){}"%lang)
      pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'ERR_' not in m.text else None)
      heb=set();ov=False
      for li in [1,2,3]:
        await pg.goto(URL+f'#lesson-18-{li}');await pg.wait_for_timeout(500)
        if li==1:
          for i in range(11): await pg.click(f'[data-dm="{i}"]')
        if li==2:
          await pg.fill('#dmT','0.1');await pg.click('#dmNext');await pg.click('#dmNext');heb|=set(await pg.evaluate(HEB));await pg.click('#dmRe')
          await pg.click('[data-et="i"]')
          for t in ['sun','house','robot']: await pg.click(f'[data-tg="{t}"]')
          for _ in range(8): await pg.click('#dmStep')
          heb|=set(await pg.evaluate(HEB))
          await pg.click('[data-et="s"]')
          for _ in range(6): await pg.click('#dmAdd')
          await pg.click('#dmPlay')
        if li==3:
          for _ in range(6): await pg.click('#dmGo')
          heb|=set(await pg.evaluate(HEB));await pg.click('#dmYes');heb|=set(await pg.evaluate(HEB))
          await pg.click('#dmR')
          for _ in range(6): await pg.click('#dmGo')
          await pg.click('#dmNo')
        heb|=set(await pg.evaluate(HEB));ov=ov or await pg.evaluate("document.documentElement.scrollWidth>innerWidth")
      res[lang]={'errors':errs,'overflow':ov,'hebrew_left':sorted(heb) if lang=='en' else '-'}
      ok=ok and not errs and not ov and (lang=='he' or not heb)
      await ctx.close()
    print(json.dumps(res,ensure_ascii=False,indent=1));print('PASS' if ok else 'FAIL');await b.close()
asyncio.run(main())
