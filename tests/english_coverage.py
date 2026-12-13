import asyncio,json,sys
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+''
INIT="try{if(window===top&&location.protocol==='file:'){localStorage.setItem('aimeefes_lang','en');sessionStorage.setItem('aimeefes_cur','__guest');if(!sessionStorage.getItem('sd')){sessionStorage.setItem('sd','1');const s={v:4,name:'Noa',seenTut:1,xp:2600,done:{},quiz:{},cunl:{},tex:{A:90},qc:{0:9},mb:{'c0q1':[1,0]},last:{h:'lesson-2-1',t:Date.now()-7200000},sess:[[Date.now()-86400000,Date.now()-86000000,7]]};for(let c=0;c<19;c++){s.cunl[c]=1;s.quiz[c]=c<8?90:0;for(let l=0;l<3;l++)s.done[c+'-'+l]=1}localStorage.setItem('aimeefes_v1',JSON.stringify(s))}}}catch(e){}"
JS="""()=>{const H=/[\\u0590-\\u05FF]/,out=new Set();const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT);let n;
while((n=w.nextNode())){if(n.nodeType===3){const p=n.parentElement;if(!p||p.closest('script,style,textarea,[data-noi18n]'))continue;const cs=getComputedStyle(p);if(cs.display==='none')continue;if(H.test(n.nodeValue))out.add(n.nodeValue.trim())}else{for(const a of ['aria-label','title','placeholder','alt']){const v=n.getAttribute(a);if(v&&H.test(v))out.add('@'+v)}}}return [...out]}"""
VIEWS=['home','path','path-5','path-12','path-17','lesson-17-1','lesson-17-2','lesson-17-3','path-18','lesson-18-1','lesson-18-2','lesson-18-3','path-19','lesson-19-1','lesson-19-2','lesson-19-3','games','glossary','lesson-1-3','lesson-3-1','lesson-5-3','lesson-10-2','project-story','project-timer','lesson-1-1','lesson-1-2','lesson-12-2','lesson-6-3','lesson-14-1','lesson-16-1','projects','project-memory','project-grades','project-planner','project-quiz','project-bot','project-mine','lab','arena','progress','exams','rewards','parents','install','remind']
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':1366,'height':900});await ctx.add_init_script(INIT)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    allm={}
    await pg.goto(URL);await pg.wait_for_timeout(700)
    for v in VIEWS:
      await pg.goto(URL+'#'+v);await pg.wait_for_timeout(350)
      for t in await pg.evaluate(JS): allm.setdefault(t,v)
    # modals: settings, quiz
    for v in ['exam-1','exam-12','exam-17','exam-18','exam-19','exam-3','texam-D','placement','final','review']:
      await pg.goto(URL+'#'+v);await pg.wait_for_timeout(300)
      for t in await pg.evaluate(JS): allm.setdefault(t,v)
      for _ in range(25):
        o=pg.locator('#quizBox .opt:not([disabled])')
        if await pg.locator('#prmIn:not([disabled])').count(): await pg.fill('#prmIn','x');await pg.click('#prmChk')
        elif await pg.locator('#ordChk').count(): await pg.click('#ordChk')
        elif await o.count(): await o.first.click()
        else: break
        for t in await pg.evaluate(JS): allm.setdefault(t,v)
        await pg.click('#qNext')
      for t in await pg.evaluate(JS): allm.setdefault(t,v+'-end')
    await pg.goto(URL+'#home');await pg.wait_for_timeout(300);await pg.click('#setBtn');await pg.wait_for_timeout(300)
    for t in await pg.evaluate(JS): allm.setdefault(t,'settings')
    await pg.keyboard.press('Escape')
    await pg.evaluate("tutorial&&0")if False else None
    await pg.click('#helpBtn');await pg.wait_for_timeout(500)
    for t in await pg.evaluate(JS): allm.setdefault(t,'tutorial')
    # gate
    await pg.evaluate("sessionStorage.removeItem('aimeefes_cur')");await pg.goto(URL);await pg.wait_for_timeout(500)
    for t in await pg.evaluate(JS): allm.setdefault(t,'gate')
    __import__('os').makedirs('/tmp/t5',exist_ok=True)
    json.dump(allm,open('/tmp/t5/missing.json','w'),ensure_ascii=False,indent=0)
    print('missing',len(allm),'errs',errs[:5])
    await b.close()
asyncio.run(main())
