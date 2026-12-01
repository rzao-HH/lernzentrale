"""Lernplan Mathe (Dezimalzahlen): Lernen-Zeilen mit Tipp „Lernkarten und Wissen“, Knopf wählt die Pakete und markiert Wissen und Lernkarten;
Wiederholen-Zeilen markieren Aufgaben-Mission und Lernkarten. Nur Dezimal-Pakete (9–16) im Plan."""
import asyncio
from harness import *
SEED="localStorage.setItem('lernplan-winkel@u1',JSON.stringify({n:5,done:[],today:%d,ok:%s,ver:'dez1'}));localStorage.setItem('lzp-W@u1',JSON.stringify({count:%d,doneDate:'',log:{}}));"
async def frame(br,day):
    c=await br.new_context(viewport={'width':1024,'height':1000}); await c.route('**/*',handle)
    await c.add_init_script(acct('Robin')+SEED%(day,list(range(1,day)),day-1))
    p=await c.new_page(); errs=[]; p.on('pageerror',lambda e:errs.append(str(e)))
    await p.goto('http://app.test/#W'); await p.wait_for_timeout(3000)
    return p,[x for x in p.frames if x.url.split('?')[0].endswith('winkel.html')][0],errs
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch()
    p,f,errs=await frame(br,2)
    rows=[await r.inner_text() for r in await f.query_selector_all('.lzh-row')]
    for r in rows: print('ROW',r.replace('\n',' | '))
    learn=[r for r in rows if r.startswith('📘')]; assert learn and all('Lernkarten' in r for r in learn),learn
    assert not any(x in ' '.join(rows) for x in ['Spitz','Kompass','Winkel benennen']),rows
    await (await f.query_selector('.lzh-row:has-text("Lernkarten") .lzh-btn')).click(); await p.wait_for_timeout(400)
    sel=await f.evaluate("__wkT.G()===null?JSON.parse(localStorage.getItem('winkelakademie-v1')||'{}').sel:null"); print('sel',sel); assert sel and all(s in ['p9','p10','p11','p12','p13','p14','p15','p16'] for s in sel)
    hl=sorted([await e.get_attribute('data-m') for e in await f.query_selector_all('.mode.hl')]); print('hl lernen',hl); assert hl==['cards','learn'],hl
    labs=[(await x.inner_text()).strip() for x in await f.query_selector_all('.lzh-btn')]; assert sum(l.startswith('✓') for l in labs)==1,labs
    p,f,errs2=await frame(br,3)
    rows=[await r.inner_text() for r in await f.query_selector_all('.lzh-row')]
    for r in rows: print('ROW3',r.replace('\n',' | '))
    await (await f.query_selector('.lzh-row:has-text("Wiederholen") .lzh-btn')).click(); await p.wait_for_timeout(400)
    hl=sorted([await e.get_attribute('data-m') for e in await f.query_selector_all('.mode.hl')]); print('hl wdh',hl); assert hl==['cards','task'],hl
    print('errors',errs+errs2); assert not errs+errs2
    await br.close()
asyncio.run(main())
