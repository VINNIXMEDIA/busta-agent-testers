"""What a visitor does on a page. Each gives (address, function(page) -> facts)."""
SAY = {
 "en": ["I rent my flat to Omar for 45,000 a month", "I build an AI chatbot for a clinic for 3,000", "I am a freelance designer and make a logo for a cafe", "Our agency runs social media for a restaurant, 500 a month", "I hire a plumber to fix my kitchen", "I lend my brother 2 million"],
 "ar": ["أؤجر شقتي لعمر بـ 45 ألف بالشهر", "أبرمج روبوت محادثة بالذكاء الاصطناعي لعيادة", "أنا مصمم حر وأصمم شعاراً لمقهى", "وكالتنا تدير حسابات مطعم على وسائل التواصل بـ 500 بالشهر", "أريد سباكاً يصلح مطبخي", "أقرضت أخي مليونين"],
 "nl": ["Ik verhuur mijn huis aan Omar voor 1.250 per maand", "Ik bouw een AI-chatbot voor een kliniek voor 3.000", "Ik ben zzp'er en ontwerp een logo voor een café", "Ons bureau doet de social media van een restaurant voor 500 per maand", "Ik huur een loodgieter in voor mijn keuken", "Ik heb mijn broer 2.000 geleend"],
}
FIND = {"en": ["rent", "freelance", "AI", "website", "loan", "xyz"], "ar": ["إيجار", "مستقل", "ذكاء اصطناعي", "موقع", "قرض", "ءءء"], "nl": ["huur", "zzp", "AI", "website", "lening", "xyz"]}

def baseet_sentence(url, lang):
    def act(p):
        out = []
        for s in SAY[lang]:
            p.fill("#find", s); p.wait_for_timeout(350)
            got = p.locator(".got").first
            out.append([s, got.inner_text().replace("\n", " | ")[:260]])
        return out
    yield url + "/", act

def baseet_search(url, lang):
    def act(p):
        box = p.locator(".srch input").first; box.scroll_into_view_if_needed(); out = []
        p.wait_for_selector(".dirs section button", timeout=20000)
        out.append(["countries", p.locator(".dirh .seg button").all_inner_texts()])
        for w in FIND[lang]:
            box.fill(w); p.wait_for_timeout(250); out.append([w, p.locator(".dirs section button").count(), p.locator(".dirs section button").all_inner_texts()[:6]])
        return out
    yield url + "/", act

def baseet_money(url, lang):
    def act(p):
        box = p.locator("#rent"); box.scroll_into_view_if_needed(); out = []
        for v in ["", "abc", "-5", "0", "٤٥٠٠٠", "1250.50", "99999999999999"]:
            box.fill(v); p.wait_for_timeout(120); out.append([v, box.input_value(), p.locator(".cla p").inner_text()[:220]])
        return out
    yield url + "/", act

def baseet_start(url, lang):
    def act(p):
        out = []; p.fill("#find", SAY[lang][0]); p.wait_for_timeout(300)
        p.locator(".gt button.go").click(); p.wait_for_timeout(700)
        out.append(p.locator("[role=dialog]").first.inner_text()[:500] if p.locator("[role=dialog]").count() else "no box")
        b = p.locator("[role=dialog] button.go")
        if b.count(): b.last.click(); p.wait_for_timeout(1500)
        out.append(p.url); return out
    yield url + "/", act

ACTS = {f.__name__: f for f in (baseet_sentence, baseet_search, baseet_money, baseet_start)}
