import asyncio
from playwright.async_api import async_playwright
import os,threading,functools,http.server
# Served over HTTP like GitHub Pages: with file:// Chromium sometimes loses a sessionStorage write made right before location.reload(), which made this test flaky.
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
class _Q(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a): pass
_srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(_Q,directory=ROOT))
threading.Thread(target=_srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/index.html'%_srv.server_address[1]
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
    await pg.wait_for_function("!!localStorage.getItem('aimeefes_users')&&!!document.querySelector('#sdUser')",timeout=15000)
    await pg.wait_for_timeout(300)
    st=await pg.evaluate("[localStorage.getItem('aimeefes_users'),localStorage.getItem('aimeefes_v1'),JSON.parse(localStorage.getItem('aimeefes_v1:u:noa1')||'{}').xp,document.querySelector('#sdUser').innerText]")
    r['users']=st[0][:120];r['guest_left']=(st[1] or 'None')[:80];r['user_xp']=st[2];r['side']=st[3].replace('\n',' | ')
    # logout -> remember off -> gate
    async with pg.expect_navigation(): await pg.click('#sdOut')
    await pg.wait_for_selector('[data-gu="noa1"]',timeout=15000);r['gate_after_logout']=await pg.locator('#gate').count()
    await pg.click('[data-gu="noa1"]');await pg.fill('#gP','wrong');await pg.click('.gbtn');await pg.wait_for_timeout(300);r['wrongpw']=await pg.locator('#gErr').inner_text()
    await pg.fill('#gP','ab12')
    async with pg.expect_navigation(): await pg.click('.gbtn')
    await pg.wait_for_function("!document.querySelector('#gate')&&!!document.querySelector('#sdUser')",timeout=15000);r['in_again']=await pg.evaluate("[sessionStorage.getItem('aimeefes_cur'),!!document.querySelector('#gate'),document.querySelector('#sdUser').innerText,localStorage.getItem('aimeefes_users').slice(-40),sessionStorage.getItem('x0')]")
    # new page in same context (new tab, session not shared) -> remember? rem=0 after logout so gate expected unless remembered
    pg2=await ctx.new_page();await pg2.goto(URL);await pg2.wait_for_timeout(500);r['newtab_gate']=await pg2.locator('#gate').count()
    # guest
    async with pg2.expect_navigation(): await pg2.click('#gGuest')
    await pg2.wait_for_function("!document.querySelector('#gate')",timeout=15000);r['guest_ok']=await pg2.locator('#gate').count()==0
    for k,v in r.items(): print(k,'=>',v)
    print('errs',errs)
    await b.close()
asyncio.run(main())
