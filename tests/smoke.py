#!/usr/bin/env python3
"""Rauchtest der Firebase-Variante im Browser (Playwright, ohne Netz).
   python3 tests/smoke.py        (benötigt: pip install playwright && playwright install chromium)"""
import re, sys, pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent
URL = (R / "app/src/main/assets/index.html").as_uri()
MOCK = (R / "tests/mock-firebase.js").read_text()
fails = []
def check(name, cond, info=""):
    print(("OK   " if cond else "FAIL ") + name + (" – " + str(info) if info and not cond else ""))
    if not cond: fails.append(name)
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 390, "height": 900})
    ctx.route(re.compile(r"gstatic\.com"), lambda r: r.fulfill(body="", content_type="application/javascript"))
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(MOCK); pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("window.__U.isOwner=()=>true;render()"); pg.wait_for_timeout(300)
    pg.type('input[placeholder="Dein Admin-Passwort"]', "boss1234", delay=2)
    pg.type('input[placeholder^="Geschäftspasswort"]', "biz5678", delay=2)
    pg.click("text=Einrichten"); pg.wait_for_timeout(1500)
    ev = pg.evaluate; ev('document.getElementById("clm")&&document.getElementById("clm").remove()')
    # Standard: nur Kalender, News, Notizen, Bestellungen
    check("Heute standardmäßig aus", ev('offTab("today")') is True)
    check("Dienstplan standardmäßig aus", ev('destOff("plan")') is True)
    check("Kalender/News/Notizen/Bestellungen an", ev('["cal","news","notes","orders"].every(k=>!destOff(k))'))
    ev('()=>{cfg.mods={plan:true};save()}'); check("Modul einschaltbar", ev('destOff("plan")') is False)
    # Aufgabe zuweisen + Suche
    ev('async()=>{data.members.push({id:"u9",name:"Anna Test",first:"Anna"});await addTask("Kühlschrank prüfen",today(),0,{id:"u9",name:"Anna"})}'); pg.wait_for_timeout(300)
    check("Aufgabe hat Empfänger", ev('data.tasks.some(t=>t.toId==="u9")'))
    # Wochentags-Wiederholung
    hits = ev('()=>{const e={date:"2026-12-07",rep:"w",wd:[1,4]},r=[];for(let i=0;i<14;i++){const d=addD("2026-12-07",i);if(evHit(e,d))r.push(d.slice(8))}return r.join(",")}')
    check("Wiederholung Mo+Do", hits == "07,10,14,17", hits)
    # Vorbestellung mit Vorlaufzeit
    ev('()=>{goTop("orders")}'); pg.wait_for_timeout(300)
    ev('()=>{A.pre={t:0,date:addD(today(),3),cust:"Meier",tel:"",text:"Schoko"};render()}'); pg.wait_for_timeout(200)
    pg.click("text=Vorbestellen"); pg.wait_for_timeout(300)
    check("zu kurzfristig abgelehnt", ev("data.orders.length") == 0)
    ev('()=>{A.pre.date=addD(today(),8);render()}'); pg.wait_for_timeout(200)
    pg.click("text=Vorbestellen"); pg.wait_for_timeout(400)
    check("Vorbestellung gespeichert", ev("data.orders.length") == 1)
    # Passwort zurücksetzen
    ev('async()=>{await register("Anna","Test","alt12345","biz5678")}'); pg.wait_for_timeout(800)
    ev('()=>{delete cfg.sess;A.ok=false;render()}'); pg.wait_for_timeout(200)
    check("Passwort-vergessen-Knopf", ev('[...document.querySelectorAll("button")].some(b=>/Passwort vergessen/.test(b.textContent))'))
    check("setPass", ev('async()=>await setPass("anna-test","tmp9876")') is True)
    ev('async()=>{await login("Anna","Test","alt12345")}'); pg.wait_for_timeout(500)
    check("altes Passwort ungültig", ev("A.ok") is False)
    ev('async()=>{await login("Anna","Test","tmp9876")}'); pg.wait_for_timeout(600)
    check("Zwangs-Passwortwechsel", ev("!!A.mc&&!A.ok") is True)
    ev('async()=>{await setMine("neu55555")}'); pg.wait_for_timeout(600)
    check("eigenes Passwort gesetzt", ev("A.ok") is True)
    check("keine JS-Fehler", not errs, errs)
    b.close()
print("\n%d Fehler" % len(fails)); sys.exit(1 if fails else 0)
