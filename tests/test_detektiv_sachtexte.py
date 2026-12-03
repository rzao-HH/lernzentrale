"""Detektiv-Büro, Thema Sachtexte (7.33.0): Umschalter Grammatik | Sachtexte mit gemerkter Auswahl, sieben neue Akten (p7–p13),
neue Aufgabentypen (Schlüsselwörter antippen, Abschnitte schneiden, Überschriften zuordnen, Zeile finden), Fallen aus Robins Blättern,
„Fall lösen“ über einen ganzen Text, Checkliste mit Schulaufgaben – und alles passt auf ein 390-px-Handy."""
import asyncio
from harness import *
def fr(p):return [x for x in p.frames if x.url.split('?')[0].endswith('detektiv.html')][0]
async def over(f):return await f.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
async def main():
  async with async_playwright() as pw:
    br=await pw.chromium.launch();c=await br.new_context(viewport={'width':390,'height':844});await c.route('**/*',handle);await c.add_init_script(acct('Robin'))
    p=await c.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
    await p.goto('http://app.test/#D');await p.wait_for_timeout(2500);f=fr(p)
    # Daten: Schlüsselwörter, Zeilen und Wörter kommen im Text vor; Multiple Choice eindeutig
    r=await f.evaluate("""(()=>{const D=__D,bad=[];D.TX.forEach(T=>{T.kw.forEach((ks,i)=>ks.forEach(ph=>ph.split(' ').forEach(w=>{if(!T.paras[i].split(' ').some(x=>D.wn(x)===D.wn(w)))bad.push('kw '+T.id+i+' '+w);})));
        T.qs.forEach(q=>{if(q[3]&&!D.findLines(T,q[3]).length)bad.push('zeile '+q[3]);});if(T.heads.length!==T.paras.length)bad.push('heads '+T.id);});
      const S=D.ITEMS.filter(i=>/^p(7|8|9|1[0-3])$/.test(i.p));S.filter(i=>i.t==='mc').forEach(i=>{if(!i.o.includes(i.a)||new Set(i.o).size!==i.o.length)bad.push('mc '+i.s);});
      const cnt={};S.forEach(i=>cnt[i.p]=(cnt[i.p]||0)+1);const typ={};S.forEach(i=>typ[i.t]=(typ[i.t]||0)+1);
      return{bad,cnt,typ,arena:window.__lzArena.I.filter(i=>i.doc).length,tx:D.TX.length};})()""")
    print(r);assert not r['bad'] and r['arena']==0 and r['tx']==6 and all(r['cnt'].get('p%d'%k,0)>=8 for k in range(7,14)),r
    assert all(r['typ'].get(t,0)>=6 for t in ('kw','cut','match','line')),r['typ']
    # Umschalter: Grammatik zeigt nur Akten 1–6 und Grammatik-Übungen; Sachtexte nur 7–13
    packs=await f.evaluate("[...document.querySelectorAll('.pack')].map(b=>b.dataset.p)");modes=await f.evaluate("[...document.querySelectorAll('.mode')].map(b=>b.dataset.m)")
    assert packs==['p1','p2','p3','p4','p5','p6'] and 'verb' in modes and 'fall' not in modes,(packs,modes)
    assert 'NEU' in await f.inner_text('.topics')
    await f.click('.pack[data-p="p3"]');await p.wait_for_timeout(100)   # Grammatik-Auswahl p1+p3
    await f.click('[data-topic="sach"]');await p.wait_for_timeout(200)
    packs=await f.evaluate("[...document.querySelectorAll('.pack')].map(b=>b.dataset.p)");modes=await f.evaluate("[...document.querySelectorAll('.mode')].map(b=>b.dataset.m)")
    assert packs==['p7','p8','p9','p10','p11','p12','p13'] and 'verb' not in modes and 'tense' not in modes,(packs,modes)
    assert {'fall','kwj','abs','lupe','verhoer','book','regel','test','write','blitz'}<=set(modes),modes
    assert await f.evaluate("__D.S().sel")==['p7'] and 'NEU' not in await f.inner_text('.topics')
    await p.screenshot(path=OUTDIR+'sach-home.png');assert await over(f)<=1
    await f.click('.pack[data-p="p12"]');await f.click('[data-topic="gram"]');await p.wait_for_timeout(150)
    assert sorted(await f.evaluate("__D.S().sel"))==['p1','p3']
    await f.evaluate("lzSelect('p9','rep')");await p.wait_for_timeout(150)   # Lernplan/„Heute lohnt sich“ wechselt das Thema
    assert await f.evaluate("__D.S().topic")=='sach' and await f.evaluate("[...document.querySelectorAll('.mode.hl')].length")>0
    await f.click('[data-topic="gram"]');await f.click('[data-topic="sach"]');await p.wait_for_timeout(100)
    assert await f.evaluate("__D.S().sel")==['p9']
    # Schlüsselwörter: alle Ziel-Wörter → richtig; ganzer Abschnitt markiert → falsch mit Hinweis
    async def kw(all_words):
      await f.evaluate("__D.run('kwj',[__D.ITEMS.find(i=>i.t==='kw'&&i.T==='insekten'&&i.i===1)])")
      tg=await f.evaluate("""(()=>{const T=__D.TX.find(t=>t.id==='insekten'),toks=T.paras[1].split(' '),tg=new Set(T.kw[1].flatMap(p=>p.split(' ').map(__D.wn)));return toks.map((w,i)=>tg.has(__D.wn(w))?i:-1).filter(i=>i>=0);})()""")
      n=await f.evaluate("document.querySelectorAll('.w').length")
      for i in (range(n) if all_words else tg): await f.click(f'.w[data-i="{i}"]')
      await f.click('#chk');await p.wait_for_timeout(100);return ' '.join((await f.inner_text('.fbox')).split())
    t=await kw(False);assert t.startswith('✓'),t
    t=await kw(True);print(t[:140]);assert t.startswith('✗') and 'keine ganzen Sätze' in t,t
    # Abschnitte schneiden: genau an den Absatzgrenzen
    await f.evaluate("__D.run('abs',[__D.ITEMS.find(i=>i.t==='cut'&&i.T==='insekten')])")
    need=await f.evaluate("""(()=>{const T=__D.TX.find(t=>t.id==='insekten');let k=0,o=[];T.paras.forEach((p,pi)=>{if(pi)o.push(k);k+=__D.sents(p).length;});return o;})()""")
    assert need==[3,8,10],need
    for i in need: await f.click(f'.scis[data-i="{i}"]')
    await p.screenshot(path=OUTDIR+'sach-cut.png');await f.click('#chk');await p.wait_for_timeout(100);assert (await f.inner_text('.fbox')).startswith('✓')
    # Überschriften zuordnen (eine bleibt übrig)
    await f.evaluate("__D.run('abs',[__D.ITEMS.find(i=>i.t==='match'&&i.T==='insekten')])")
    for h in ['Verbreitung von Insekten','Insekten sind nützlich','Manche Insekten schaden auch','Jedes Tier ist wichtig']:
      await f.click(f'.mtiles .tile:text-is("{h}")')
    assert await f.evaluate("document.querySelectorAll('.mtiles .tile').length")==1
    await p.screenshot(path=OUTDIR+'sach-match.png');assert await over(f)<=1
    await f.click('#chk');await p.wait_for_timeout(100);assert (await f.inner_text('.fbox')).startswith('✓')
    # Zeile finden
    await f.evaluate("__D.run('lupe',[__D.ITEMS.find(i=>i.t==='line'&&i.T==='piranha'&&/größer/.test(i.find))])")
    good=await f.evaluate("(()=>{const q=__D.G().qs[0];return __D.findLines(__D.TX.find(t=>t.id==='piranha'),q.find);})()")
    await f.click(f'.ln[data-i="{good[0]}"]');await p.wait_for_timeout(100);t=await f.inner_text('.fbox');assert t.startswith('✓') and 'Z. ' in t,t
    assert await over(f)<=1;await p.screenshot(path=OUTDIR+'sach-zeile.png')
    # Fallen aus Robins Blättern: Hochwasser angekreuzt, Wasserstand ins Schaubild, nützlich/wichtig vertauscht, „Viele Insekten“
    for sel,wrong,must in [("i=>i.tag==='sach-frage'&&/großen? Schwärme/.test(i.q)&&i.T==='piranha'",'Wenn der Wasserstand hoch ist, denn dann haben sie mehr Platz.','viel Platz'),
                           ("i=>i.doc&&i.doc.k==='map'&&i.a==='Art der Räuber'",'Wasserstand','Art der Räuber'),
                           ("i=>/^Jedes Tier ist ___/.test(i.s)",'nützlich','nützlich'),
                           ("i=>i.t==='mc'&&i.tag==='sach-ueber'&&i.o.includes('Viele Insekten')",'Viele Insekten','Zu allgemein')]:
      await f.evaluate(f"__D.run('verhoer',[__D.ITEMS.find({sel})])")
      await f.click(f'.opt[data-o="{wrong}"]');await p.wait_for_timeout(80);t=' '.join((await f.inner_text('.fbox')).split())
      assert t.startswith('✗') and must in t,(wrong,t)
    await p.screenshot(path=OUTDIR+'sach-falle.png')
    # Fall lösen: ein Text, Schritte über alle sieben Akten
    await f.evaluate("__D.home()");await f.click('[data-m="fall"]');await p.wait_for_timeout(200)
    q=await f.evaluate("__D.G().qs.map(x=>x.p+'|'+x.T)");print('Fall',q)
    assert len(q) in (8,9) and len({x.split('|')[1] for x in q})==1 and {x.split('|')[0] for x in q}=={'p%d'%k for k in range(7,14)},q
    assert 'Schritt 1 von' in await f.inner_text('.fstep')
    await f.click('.opt >> nth=0');await f.click('#nx');await p.wait_for_timeout(100);assert 'Schritt 2 von' in await f.inner_text('.fstep')
    # Checkliste: Einschätzung und Schulaufgaben werden gespeichert, die Startseite zählt mit
    await f.evaluate("__D.home()");await f.click('#clOpen');await p.wait_for_timeout(150)
    assert await f.evaluate("document.querySelectorAll('.clitem').length")==8 and await f.evaluate("document.querySelectorAll('.clt input').length")==26
    await f.click('.clst button[data-k="p7"][data-v="sicher"]');await f.click('.clst button[data-k="p13"][data-v="ueben"]');await f.click('.clt input >> nth=0')
    cls=await f.evaluate("__D.S().cls");assert cls['k']['p7']=='sicher' and cls['k']['p13']=='ueben' and list(cls['a'].values())==[True],cls
    await p.screenshot(path=OUTDIR+'sach-checkliste.png');assert await over(f)<=1
    await f.click('.clgo[data-go="p12"]');await p.wait_for_timeout(150)
    assert await f.evaluate("__D.S().sel")==['p12'];t=await f.inner_text('#clOpen');assert '1 von 7 Punkten sicher' in t and '1 von 26' in t,t
    # Lernkarten: Kopf zeigt nur die Akten des Themas
    await f.click('[data-m="book"]');await p.wait_for_timeout(150)
    chips=await f.evaluate("[...document.querySelectorAll('.chips [data-t]')].map(b=>b.dataset.t)");assert chips==['p7','p8','p9','p10','p11','p12','p13'],chips
    print('errors',errs);assert not errs;await br.close()
asyncio.run(main())
