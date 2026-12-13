# v5.3: labs in existing lessons, Planet Robots, games, glossary, home explore card,
# quiz feedback, text size and reading mode. Hebrew and English at 375px.
# Checks: no page errors, no horizontal scroll, no Hebrew left in English mode.
import asyncio,json,os,sys
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))
SHOTS=os.environ.get('SHOTS')
HEB="(sel)=>{const r=[];const root=document.querySelector(sel)||document.body;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,textarea,[data-noi18n]'))continue;if(getComputedStyle(p).display==='none')continue;if(/[\\u0590-\\u05FF]/.test(n.nodeValue))r.push(n.nodeValue.trim().slice(0,60))}return r}"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();res={};ok=True
    for lang in ['he','en']:
      ctx=await b.new_context(viewport={'width':375,'height':800},device_scale_factor=2 if SHOTS else 1)
      await ctx.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');localStorage.setItem('aimeefes_lang','%s');if(!sessionStorage.getItem('sd')){sessionStorage.setItem('sd',1);const s={v:4,name:'Noa',seenTut:1,cunl:{},done:{},quiz:{}};for(let c=0;c<19;c++)s.cunl[c]=1;[0,1,2].forEach(l=>s.done['0-'+l]=1);localStorage.setItem('aimeefes_v1',JSON.stringify(s))}}catch(e){}"%lang)
      pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
      pg.on('console',lambda m:errs.append(m.text) if m.type=='error' and 'ERR_' not in m.text else None)
      heb=set();ov=[]
      async def chk(tag,sel='body'):
        heb.update(await pg.evaluate(HEB,sel))
        if await pg.evaluate("document.documentElement.scrollWidth>innerWidth"):ov.append(tag)
      async def shot(name,sel='#demoBox'):
        if SHOTS:
          el=pg.locator(sel).first;await el.scroll_into_view_if_needed();await pg.wait_for_timeout(250);await el.screenshot(path=f'{SHOTS}/{name}_{lang}.png')
      async def lesson(h):
        await pg.goto(URL+'#'+h);await pg.wait_for_timeout(450);await pg.locator('#demoBox').scroll_into_view_if_needed()
      # labs in existing lessons
      await lesson('lesson-1-2');await pg.click('[data-lm="1"]');await pg.locator('#lnC').click(position={'x':40,'y':40});await pg.click('[data-lm="-1"]');await pg.locator('#lnC').click(position={'x':150,'y':120});await pg.click('#lnR');await chk('learn');await shot('learn')
      await lesson('lesson-1-3');await pg.fill('#tkIn','שלום עולם, AI!');await pg.click('#tkId');await pg.click('#tkId');await chk('tokens');await shot('tokens')
      await lesson('lesson-3-1')
      for k in ['r','a','f','x']: await pg.click(f'[data-pk="{k}"][data-pi="1"]')
      await chk('prompt');await shot('prompt')
      await lesson('lesson-5-3');await pg.fill('#bsR','40');await chk('bias');await shot('bias')
      await lesson('lesson-10-2');await pg.click('#ftOne');await pg.click('#ftAll');await pg.wait_for_timeout(1100);await pg.fill('#ftX','50');await pg.locator('#ftC').click(position={'x':200,'y':60});await chk('fit');await shot('fit')
      # Planet Robots
      await lesson('lesson-19-1');await pg.click('#lnR');await chk('robots1');await shot('robots1')
      await lesson('lesson-19-2');await pg.click('#rl50');await pg.click('#rl50');await pg.click('#rlOne');await pg.wait_for_timeout(1500);await chk('rl');await shot('rl');await pg.click('#rlZ')
      await lesson('lesson-19-3')
      for _ in range(5):
        await pg.click('[data-cd="0"]');await chk('cards');await pg.click('#cdN')
      await chk('cards-end');await shot('cards')
      # games
      await pg.goto(URL+'#games');await pg.wait_for_timeout(400);await chk('games');await shot('games','#v-games')
      await pg.click('#gmMem');await pg.click('[data-mm="0"]');await pg.click('[data-mm="1"]');await pg.wait_for_timeout(1000);await chk('memory');await shot('memory','#gmPlay')
      await pg.click('#gmBk');await pg.click('#gmTf')
      for _ in range(10):
        await pg.click('[data-tf="0"]')
      await chk('tf');await shot('tf','#gmPlay')
      # glossary
      await pg.goto(URL+'#glossary');await pg.wait_for_timeout(400);await chk('glossary');await shot('glossary','#v-glossary')
      await pg.fill('#glQ','טוקן' if lang=='he' else 'token');await chk('glossary-search')
      # home explore + quiz feedback
      await pg.goto(URL+'#home');await pg.wait_for_timeout(500);await chk('home');await shot('explore','#exploreBox')
      await pg.goto(URL+'#exam-1');await pg.wait_for_timeout(500)
      for _ in range(3):
        o=pg.locator('#quizBox .opt:not([disabled])')
        if await o.count():
          await o.first.click();answered=True
          try: await pg.wait_for_selector('#qExp .bitre',timeout=3000)
          except Exception: errs.append('no Bit reaction in answer feedback')
        else: break
        n=pg.locator('#qNext')
        if await n.count(): await n.click()
      await chk('quiz')
      # settings: text size + reading mode
      await pg.goto(URL+'#home');await pg.wait_for_timeout(300);await pg.click('#setBtn');await pg.click('[data-fs="2"]');await pg.click('[data-rd="1"]');await pg.keyboard.press('Escape')
      cls=await pg.evaluate("document.documentElement.className")
      if 'fs2' not in cls or ' rd' not in ' '+cls: errs.append('settings classes missing: '+cls)
      for h in ['home','lesson-19-1','glossary','games']:
        await pg.goto(URL+'#'+h);await pg.wait_for_timeout(350);await chk('fs2-'+h)
      st=await pg.evaluate("JSON.parse(localStorage.getItem('aimeefes_v1')).set")
      if st.get('fs')!=2 or st.get('rd')!=1: errs.append('settings not saved')
      res[lang]={'errors':errs,'overflow':ov,'hebrew_left':sorted(heb) if lang=='en' else '-'}
      left=heb-{'עברית','Language · שפה','שפה'}
      ok=ok and not errs and not ov and (lang=='he' or not left)
      await ctx.close()
    print(json.dumps(res,ensure_ascii=False,indent=1));print('PASS' if ok else 'FAIL');await b.close()
asyncio.run(main())
