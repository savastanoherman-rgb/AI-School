import asyncio,json,sys
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    ctx0=await b.new_context(viewport={'width':1280,'height':900});await ctx0.add_init_script("try{sessionStorage.setItem('aimeefes_cur','__guest');localStorage.setItem('aimeefes_lang','en')}catch(e){}");pg=await ctx0.new_page()
    errs=[]
    pg.on('pageerror',lambda e:errs.append('PE '+str(e)))
    pg.on('console',lambda m:errs.append('CE '+m.text) if m.type=='error' and 'fonts' not in m.text and 'ERR_' not in m.text else None)
    await pg.goto(URL);await pg.wait_for_timeout(600)
    r=await pg.evaluate('selfTest()')
    fails=[x for x in r['results'] if not x['pass']] if isinstance(r,dict) and 'results' in r else r
    print('SELFTEST',json.dumps(fails,ensure_ascii=False)[:3000])
    ra=await pg.evaluate('selfTestAsync()')
    print('ASYNC',json.dumps(ra,ensure_ascii=False))
    print('ERRS',errs)
    await b.close()
asyncio.run(main())
