import asyncio
from playwright.async_api import async_playwright
URL='file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();ctx=await b.new_context(viewport={'width':1280,'height':900})
    await ctx.add_init_script("try{if(window===top&&!sessionStorage.getItem('x0')){sessionStorage.setItem('x0',1);localStorage.setItem('aimeefes_v1',JSON.stringify({v:4,name:'דנה',seenTut:1,xp:333,done:{'0-0':1}}))}}catch(e){}")
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL);await pg.wait_for_timeout(600)
    r={}
    r['gate']=await pg.locator('#gate').count()
    r['move_opt']=await pg.locator('#gMv').count()
    await pg.fill('#gU','Noa1');await pg.fill('#gP','ab12');await pg.fill('#gP2','ab13');await pg.click('.gbtn');await pg.wait_for_timeout(200)
    r['mismatch']=await pg.locator('#gErr').inner_text()
    await pg.fill('#gU','a b');await pg.click('.gbtn');await pg.wait_for_timeout(100);r['badname']=await pg.locator('#gErr').inner_text()
    await pg.fill('#gU','Noa1');await pg.fill('#gP2','ab12');await pg.check('#gRem')
    async with pg.expect_navigation(): await pg.click('.gbtn')
    await pg.wait_for_timeout(700)
    st=await pg.evaluate("[localStorage.getItem('aimeefes_users'),localStorage.getItem('aimeefes_v1'),JSON.parse(localStorage.getItem('aimeefes_v1:u:noa1')||'{}').xp,document.querySelector('#sdUser').innerText]")
    r['users']=st[0][:120];r['guest_left']=(st[1] or 'None')[:80];r['user_xp']=st[2];r['side']=st[3].replace('\n',' | ')
    # logout -> remember off -> gate
    async with pg.expect_navigation(): await pg.click('#sdOut')
    await pg.wait_for_timeout(600);r['gate_after_logout']=await pg.locator('#gate').count()
    await pg.click('[data-gu="noa1"]');await pg.fill('#gP','wrong');await pg.click('.gbtn');await pg.wait_for_timeout(300);r['wrongpw']=await pg.locator('#gErr').inner_text()
    await pg.fill('#gP','ab12')
    async with pg.expect_navigation(): await pg.click('.gbtn')
    await pg.wait_for_timeout(1500);r['in_again']=await pg.evaluate("[sessionStorage.getItem('aimeefes_cur'),!!document.querySelector('#gate'),document.querySelector('#sdUser').innerText,localStorage.getItem('aimeefes_users').slice(-40),sessionStorage.getItem('x0')]")
    # new page in same context (new tab, session not shared) -> remember? rem=0 after logout so gate expected unless remembered
    pg2=await ctx.new_page();await pg2.goto(URL);await pg2.wait_for_timeout(500);r['newtab_gate']=await pg2.locator('#gate').count()
    # guest
    async with pg2.expect_navigation(): await pg2.click('#gGuest')
    await pg2.wait_for_timeout(1500);r['guest_ok']=await pg2.locator('#gate').count()==0
    for k,v in r.items(): print(k,'=>',v)
    print('errs',errs)
    await b.close()
asyncio.run(main())
