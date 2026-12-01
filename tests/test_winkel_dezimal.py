"""Winkel-Akademie, Dezimalzahlen (Pakete 9–16): Übersicht, jede Aufgabenart richtig und falsch lösen, Ziffernfeld mit Komma,
Plättchen/Zahlenstrahl/Ordnen per Antippen, Lernkarten, benoteter Abschlusstest, Lernplan nur Dezimal (alter Plan wird zurückgesetzt), Lernzettel."""
import asyncio,json
from harness import *
DZ="p9,p10,p11,p12,p13,p14,p15,p16"
RIGHT="(q=>q.opts?String(q.ans):q.dec?q.rightText.split(' ')[0]:q.sol)(__wkT.G().q)"
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch();c=await br.new_context(viewport={'width':1024,'height':1366});await c.route('**/*',handle)
    await c.add_init_script(acct('Robin')+"""if(!localStorage.getItem('s9')){localStorage.setItem('s9','1');localStorage.setItem('lernplan-winkel@u1',JSON.stringify({n:6,done:['p1'],today:4,ok:[1,2,3]}));localStorage.setItem('lzp-W@u1',JSON.stringify({count:3,doneDate:'',log:{1:{end:1},2:{end:2},3:{end:3}}}));}""")
    p=await c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    await p.goto('http://app.test/#W');await p.wait_for_timeout(2500)
    f=[x for x in p.frames if x.url.split('?')[0].endswith('winkel.html')][0]
    # Lernplan: alter Winkel-Plan zurückgesetzt, neuer Plan nur mit Dezimal-Paketen
    lp=await f.evaluate("JSON.parse(localStorage.getItem('lernplan-winkel@u1'))");lz=await f.evaluate("JSON.parse(localStorage.getItem('lzp-W@u1'))")
    print('Plan',lp,lz['count']);assert lp['n']==0 and lp['ver']=='dez1' and lz['count']==0
    t=await f.inner_text('#app');assert 'Dezimalzahlen' in t and 'Paket 16' in t
    await f.evaluate(f"lzSelect('{DZ}','rep')");await p.wait_for_timeout(300)
    ms=await f.evaluate("[...document.querySelectorAll('.mode')].map(b=>b.dataset.m)");print('Modi',ms);assert ms==['cards','task','test','learn'],ms
    await p.screenshot(path=OUTDIR+'dz-home.png')
    names=await f.evaluate("__wkT.dz()");print(len(names),'Aufgabenarten')
    for fn in names:
      for right in (True,False):
        await f.evaluate(f"window.__wkForce='{fn}'");await f.evaluate("__wkT.home()");await f.click('[data-m="task"]');await p.wait_for_timeout(250)
        kind=await f.evaluate("(q=>q.opts?'mc':q.dec?'dec':'inter')(__wkT.G().q)")
        if right:
          if kind=='dec':
            val=await f.evaluate(RIGHT)
            for ch in val:await f.click(f'.numpad button[data-n="{ch}"]')
            await f.click('.numpad button[data-n="ok"]')
          elif kind=='mc':await f.click(f'.tbtn[data-t="{await f.evaluate("__wkT.G().q.ans")}"]')
          else:await f.evaluate(f"__wkT.G().drawVal={RIGHT};__wkT.answer(__wkT.G().drawVal)")
        else:
          if kind=='dec':
            for ch in '9,9':await f.click(f'.numpad button[data-n="{ch}"]')
            await f.click('.numpad button[data-n="ok"]')
          elif kind=='mc':await f.click(f'.tbtn[data-t="{await f.evaluate("(__wkT.G().q.ans+1)%__wkT.G().q.opts.length")}"]')
          else:
            svg=await f.query_selector('#svg');bb=await svg.bounding_box()
            for k in range(3):await p.mouse.click(bb['x']+bb['width']*(0.3+0.2*k),bb['y']+bb['height']*0.45);await p.wait_for_timeout(80)
            dv=await f.evaluate("JSON.stringify(__wkT.G().drawVal)");assert dv!='null',(fn,'Antippen ohne Wirkung')
            if await f.evaluate("!!document.querySelector('#done')&&!document.querySelector('#done').disabled"):await f.click('#done')
            else:await f.evaluate("__wkT.answer(__wkT.G().drawVal)")
        await p.wait_for_timeout(250)
        res=await f.evaluate("(g=>g.log.length?g.log[g.log.length-1].r:null)(__wkT.G())");assert res,(fn,'keine Bewertung')
        if right:assert res['correct'],(fn,res)
        if right and fn in('t10legen','t11tippen','t12ordnen','t16kasse','t14lupe','t9tafel','t15lineal','t13feld'):await p.screenshot(path=OUTDIR+f'dz-{fn}.png')
    print('alle Aufgabenarten ok')
    await f.evaluate("window.__wkForce=null")
    # Lernkarten
    await f.evaluate("__wkT.home()");await f.click('[data-m="cards"]');await p.wait_for_timeout(200)
    n=0
    while await f.query_selector('#fc') and n<200:
      await f.click('#fc');await f.click('#know' if n%5 else '#again');n+=1
    t=await f.inner_text('#app');print('Karten',n,t[:80].replace('\n',' '));assert 'Karten geschafft' in t
    await p.screenshot(path=OUTDIR+'dz-karten-ende.png')
    # Abschlusstest: alles richtig → Note 1
    await f.evaluate(f"lzSelect('{DZ}','test')");await f.click('[data-m="test"]');await p.wait_for_timeout(300)
    for i in range(12):
      await f.evaluate(f"__wkT.answer({RIGHT})");await p.wait_for_timeout(120)
    t=await f.inner_text('#app');print('Test',' '.join(t.split())[:160]);assert 'Note 1' in t
    await p.screenshot(path=OUTDIR+'dz-test.png')
    # Wissen zeigt Dezimal zuerst
    await f.evaluate("__wkT.home()");await f.click('[data-m="learn"]');t=await f.inner_text('#app');assert t.index('Dezimalzahlen und Stellenwerttafel')<t.index('Winkelarten')
    print('errors',errs);assert not errs,errs
    # Lernzettel
    await p.goto('http://app.test/lernzettel/mathe-dezimalzahlen.html');await p.wait_for_timeout(800)
    assert len(await p.query_selector_all('.card'))==15
    await br.close()
asyncio.run(main())
