import asyncio,json,sys
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+''
GOOD="You're a patient science teacher. I'm in 7th grade and learning about AI for a test. Explain how a language model works in 5 short points, for example with an example from my phone."
errs=[]
async def solve(pg,maxq=30):
  n=0
  for _ in range(maxq):
    await pg.wait_for_timeout(50)
    if await pg.locator('#prmIn:not([disabled])').count():
      await pg.fill('#prmIn',GOOD);await pg.click('#prmChk')
    elif await pg.locator('#ordChk').count():
      await pg.click('#ordChk')
    elif await pg.locator('#quizBox .opt:not([disabled])').count():
      await pg.locator('#quizBox .opt').first.click()
    else: break
    n+=1;await pg.click('#qNext')
  return n
async def page(ctx,h,seed=None):
  for p in ctx.pages: await p.close()
  pg=await ctx.new_page()
  pg.on('pageerror',lambda e:errs.append('PE '+str(e)))
  pg.on('console',lambda m:errs.append('CE '+m.text) if m.type=='error' and 'ERR_' not in m.text else None)
  if seed: await pg.add_init_script("try{if(location.protocol==='file:'&&window===top&&!sessionStorage.getItem('sd')){sessionStorage.setItem('sd',1);const s=JSON.parse(localStorage.getItem('aimeefes_v1'));("+seed+")(s);localStorage.setItem('aimeefes_v1',JSON.stringify(s))}}catch(e){}")
  await pg.goto(URL+'#'+h);await pg.wait_for_timeout(400);return pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx=await b.new_context(viewport={'width':1280,'height':900})
    await ctx.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');localStorage.setItem('aimeefes_lang','en');if(window===top&&location.protocol==='file:'&&!localStorage.getItem('aimeefes_v1'))localStorage.setItem('aimeefes_v1',JSON.stringify({v:4,name:'טסט',seenTut:1}))}catch(e){}")
    out={}
    pg=await page(ctx,'placement');out['diag_q']=await solve(pg);out['diag_end']=(await pg.locator('#quizBox').inner_text())[:160].replace('\n',' | ')
    for li in (1,2,3):
      await pg.goto(URL+f'#lesson-1-{li}');await pg.wait_for_timeout(300)
      if await pg.locator('#doneBtn, #lDone, button:has-text("סיימתי")').count(): await pg.locator('#doneBtn, #lDone, button:has-text("סיימתי")').first.click()
    pg=await page(ctx,'exam-1',"s=>{s.done=s.done||{};for(let ci=0;ci<16;ci++)for(let li=0;li<3;li++)s.done[ci+'-'+li]=1}")
    out['ch1_q']=await solve(pg);out['ch1_end']=(await pg.locator('#quizBox').inner_text())[:100].replace('\n',' | ')
    pg=await page(ctx,'texam-D',"s=>{s.quiz=s.quiz||{};s.cunl=s.cunl||{};for(let ci=0;ci<16;ci++){s.quiz[ci]=90;s.cunl[ci]=1};s.xp=5000}")
    out['texD_q']=await solve(pg);out['texD_end']=(await pg.locator('#quizBox').inner_text())[:100].replace('\n',' | ')
    await pg.goto(URL+'#review');await pg.wait_for_timeout(300);out['review_q']=await solve(pg)
    await pg.goto(URL+'#exam-12');await pg.wait_for_timeout(300);out['ch12_q']=await solve(pg)
    pg=await page(ctx,'final',"s=>{s.xp=5000;s.tex={A:90,B:90,C:90,D:90,E:90,F:90}}");out['final_q']=await solve(pg);out['final_end']=(await pg.locator('#quizBox').inner_text())[:100].replace('\n',' | ')
    await pg.goto(URL+'#arena');await pg.wait_for_timeout(300)
    await pg.locator('[data-bl]').first.click();await pg.wait_for_timeout(200);k=0
    for _ in range(7):
      o=pg.locator('#batBox [data-bk]:not([disabled])')
      if await o.count()==0: break
      await o.first.click();k+=1;await pg.wait_for_timeout(1300)
      await pg.locator('#batBox > button.hot').click();await pg.wait_for_timeout(150)
    out['battle_clicks']=k;out['battle_end']=(await pg.locator('#batBox').inner_text())[:140].replace('\n',' | ')
    await pg.goto(URL+'#project-planner');await pg.wait_for_timeout(500)
    await pg.click('#pRun');await pg.wait_for_timeout(600)
    fr=pg.frame_locator('#projBox iframe').first
    out['planner_preview']=(await fr.locator('body').inner_text())[:120].replace('\n',' | ')
    await pg.fill('#vT','גרסה ראשונה עובדת');await pg.click('#vSave');await pg.wait_for_timeout(300)
    for c in await pg.locator('#projBox input[type=checkbox]').all(): await c.check()
    await pg.wait_for_timeout(200)
    await pg.click('#ptSave');await pg.wait_for_timeout(300)
    await pg.goto(URL+'#rewards');await pg.wait_for_timeout(300)
    buy=pg.locator('#shopBox button:has-text("קנייה"), #shopBox button:has-text("XP")')
    out['buyable']=await buy.count()
    if await buy.count(): await buy.first.click();await pg.wait_for_timeout(200)
    await pg.goto(URL+'#lab');await pg.wait_for_timeout(300)
    st=await pg.evaluate("JSON.parse(localStorage.getItem('aimeefes_v1'))")
    pp=st['proj'].get('planner',{})
    out['planner_state']={'done':pp.get('done'),'vers':len(pp.get('vers',[])),'port':pp.get('port',{}).get('on'),'steps':pp.get('steps')}
    out['spent']=st['spent'];out['owned']=st['owned'];out['mb']=len(st['mb']);out['xp']=st['xp'];out['tex']=st['tex'];out['topen']=st['topen'];out['pl']=st['pl'];out['bat']=st['bat']
    for k2,v in out.items(): print(k2,'=>',v)
    print('ERRS',errs)
    await b.close()
asyncio.run(main())
