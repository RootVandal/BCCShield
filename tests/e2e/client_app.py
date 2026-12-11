"""End-to-end pass of the client app against the local preview: scenarios 1-3, controls, RU/KZ, widths,
no external requests, screenshots for docs/screens. Needs a running local server on :8765 and `pip install playwright`. Run: python tests/e2e/client_app.py <out_dir>"""
import json, sys, time
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = "http://localhost:8765"
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
log, external, errors = [], set(), []
N = lambda x: (x or "").replace(" ", " ").replace(" ", " ")
def reset(page):
    try: page.evaluate("api('/api/demo/reset', {body:{}})")
    except Exception: pass          # the page reloads itself on the reset event
    time.sleep(6)

def ok(name, cond, detail=""):
    log.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))

with sync_playwright() as pw:
    br = pw.chromium.launch()
    def track(ctx):
        ctx.on("request", lambda r: urlparse(r.url).hostname not in ("localhost", "127.0.0.1", None) and not r.url.startswith(("data:", "blob:")) and external.add(r.url))
    desk = br.new_context(viewport={"width": 1440, "height": 950}); track(desk)
    admin = desk.new_page()
    admin.goto(BASE + "/"); admin.wait_for_load_state("networkidle")
    links = admin.evaluate("fetch('/api/demo/links').then(r=>r.json())")
    rel_url = next(v for v in json.dumps(links).replace('"', ' ').split() if "/relative" in v and "rk=" in v)
    key_url = next(v for v in json.dumps(links).replace('"', ' ').split() if "/analyst" in v and "key=" in v)
    if not rel_url.startswith("http"): rel_url = BASE + rel_url[rel_url.index("/relative"):]
    if not key_url.startswith("http"): key_url = BASE + key_url[key_url.index("/analyst"):]
    admin.goto(key_url); admin.wait_for_load_state("networkidle")       # stores the presenter key for this origin
    reset(admin)

    rel = desk.new_page(); rel.goto(rel_url); rel.wait_for_load_state("networkidle")
    analyst = admin; analyst.goto(BASE + "/analyst"); analyst.wait_for_load_state("networkidle")

    # ---- desktop: phone frame + presenter panel -------------------------------------------------------
    cl = desk.new_page(); cl.on("pageerror", lambda e: errors.append(str(e)))
    cl.on("console", lambda m: m.type == "error" and errors.append(m.text))
    cl.goto(BASE + "/client?c=1"); cl.wait_for_selector("#tabbar .tab")
    ov = lambda p=cl: N(p.evaluate("document.querySelector('#overlay').innerText"))
    T = lambda page, sel="body": N(page.inner_text(sel))
    step = lambda i: cl.locator("#demo-panel li.step").nth(i).click()
    ok("пульт ведущего спрятан, пока не нажата кнопка «Сценарии»", not cl.locator("#demo-panel li.step").first.is_visible() and cl.locator("#panel-handle").is_visible())
    cl.screenshot(path=str(OUT / "00_stage_closed.png"))
    cl.click("#panel-handle"); cl.wait_for_timeout(500)      # stays open after reloads (localStorage)
    ok("панель ведущего: 10 шагов", cl.locator("#demo-panel li.step").count() == 10 and cl.locator("#demo-panel li.step").first.is_visible())
    ok("плашка «Демо»", "не продукт АО «Банк ЦентрКредит»" in cl.inner_text("#demo-tag"))
    ok("главная: 6 быстрых действий, 5 вкладок", cl.locator(".qa-item").count() == 6 and cl.locator("#tabbar .tab").count() == 5)
    ok("нет полей пароля/PIN/CVV", cl.locator("input[type=password]").count() == 0)
    cl.screenshot(path=str(OUT / "00_stage_desktop.png"))

    # scenario 1: account takeover (Fraud DNA), no call
    cl.wait_for_selector("#screen .dna-banner")
    ok("С1 главная: карточка Fraud DNA «вход с вашего устройства»", "вашего устройства" in T(cl, "#screen .dna-banner") and cl.locator("#screen .dna-banner.alarm").count() == 0)
    step(0); cl.wait_for_selector("#screen .dna-banner.alarm")
    ok("С1.1 вход с нового устройства: карточка Fraud DNA красная", "нового устройства" in T(cl, "#screen .dna-banner"))
    rel.wait_for_timeout(800); ok("С1.1 /relative: тревога Fraud DNA о новом устройстве", "Fraud DNA" in T(rel) and "нового устройства" in T(rel), T(rel)[:400])
    step(1); cl.wait_for_function("document.querySelector('#overlay').innerText.includes('приостановлен')")
    ok("С1.2 захват аккаунта: пауза и «не похоже на вас: новое устройство»", "не похожа на вас" in ov() and "новое устройство" in ov())
    rel.wait_for_timeout(800); ok("С1.2 /relative: запрос 850 000 с объяснением", "850 000" in T(rel) and "новое устройство" in T(rel))
    analyst.wait_for_timeout(800); ok("С1.2 /analyst: метрика «Остановлено Fraud DNA» = 1 и открыта карточка Fraud DNA",
        "остановлено fraud dna" in T(analyst).lower() and "денежный след" in T(analyst, "#detail").lower() and analyst.evaluate("A.metrics.dna_paused") == 1)
    cl.evaluate("closePaused()")
    step(2); cl.wait_for_selector("#screen .rprofile")
    ok("С1.3 «Мой цифровой профиль»: рейтинг и «новое устройство»", "новое устройство" in T(cl, "#screen") and "/100" in T(cl, "#screen"))

    # scenario 2: money trail of the recipient
    step(3); cl.wait_for_selector("#recip-check .rprofile.danger")
    txt = T(cl, "#recip-check")
    ok("С2 плохой получатель — «возможно мошенничество», признаки", "возможно мошенничество" in txt and "/100" in txt and cl.locator("#recip-check .rf").count() >= 2, txt)
    step(4); cl.wait_for_function("document.querySelector('#recip-check').innerText.includes('проверен')")
    ok("С2 хороший получатель — одна спокойная строка", cl.locator("#recip-check .rprofile").count() == 0, T(cl, "#recip-check"))

    # scenario 3: call and family (the presenter resets the device to Saule's own phone)
    step(5); cl.wait_for_selector("#overlay .banner")
    ok("С3.1 звонок: жёлтый баннер, риск 65%", "подозрительный звонок" in ov() and cl.evaluate("S.call.risk") == 0.65)
    ok("С3.1 пилюля звонка красная, устройство снова своё", cl.locator(".call-pill.hot").count() == 1 and cl.evaluate("S.client.device_id") == "iphone-saule")
    rel.wait_for_timeout(800); ok("С3.1 /relative видит звонок", "подозрительный звонок" in T(rel))
    ok("С3.1 /analyst видит звонок", "65%" in T(analyst))
    step(6); cl.wait_for_function("document.querySelector('#overlay').innerText.includes('Заявка отправлена')")
    ok("С3.2 кредит: заявка ушла Айдару", "Айдар" in ov())
    step(7); cl.wait_for_function("document.querySelector('#overlay').innerText.includes('приостановлен')")
    ok("С3.3 перевод на паузе, pending_relative", cl.evaluate("S.pending.status") == "pending_relative" and "Kaspi •• 4417" in ov())
    rel.wait_for_timeout(800); body = T(rel)
    ok("С3.3 /relative: запрос на 2 000 000 и кредит", "2 000 000" in body and "1 500 000" in body and "редит" in body, body[:600])
    rel.locator("button", has_text="Отклонить").first.click()
    cl.wait_for_function("document.querySelector('#overlay').innerText.includes('Перевод отменён')")
    ok("С3.3 отказ сына: «деньги в безопасности»", "в безопасности" in ov() and cl.evaluate("S.client.balance") == 2300000)
    analyst.wait_for_timeout(800); ok("С3.3 /analyst: «Отклонён» и сигнал в АФЦ", "Отклонён" in T(analyst) and "АФЦ" in T(analyst))
    cl.evaluate("closePaused(); S.call && endCall('end')"); cl.wait_for_timeout(700)

    # controls
    step(8); cl.wait_for_function("S.call && S.call.source === 'phone'")
    cl.wait_for_timeout(500)
    ok("Контроль: звонит сын — риск 0, без баннера", cl.evaluate("S.call.risk") == 0 and ov().strip() == "")
    cl.evaluate("endCall('end')"); cl.wait_for_timeout(600)
    step(9); cl.wait_for_function("document.querySelector('#overlay').innerText.includes('Перевод выполнен')")
    ok("Контроль DNA: перевод сыну 40 000 проходит сразу", "40 000" in ov())
    cl.evaluate("closeOverlay(); S.pending = null; go('home')")

    # presenter cheat sheet: numbers that show each rating level; typed input is digits only, in groups of four
    reset(cl)
    cl.goto(BASE + "/client?c=1"); cl.wait_for_selector("#tabbar .tab")
    cl.locator(".side-tabs button", has_text="Номера").click(); cl.wait_for_timeout(200)
    got = []
    for i in range(cl.locator(".num-row").count()):
        cl.locator(".num-row").nth(i).click(); cl.wait_for_timeout(1500)
        got.append("danger" if cl.locator("#recip-check .rprofile.danger").count() else "warn" if cl.locator("#recip-check .rprofile.warn").count() else "safe" if cl.locator("#recip-check .rsafe").count() else "new")
    ok("шпаргалка номеров: опасный, под вопросом, проверенный, новый", got == ["danger", "danger", "warn", "warn", "safe", "safe", "new"], str(got))
    cl.locator(".side-tabs button", has_text="Сценарии").click()
    cl.evaluate("go('transfer')"); cl.wait_for_selector("#f-card"); cl.locator("#screen .chip", has_text="Kaspi").click(); cl.wait_for_timeout(200)
    cl.locator("#f-card").click(); cl.wait_for_timeout(150); cl.keyboard.type("12312312abc31231234417999", delay=10)
    ok("номер карты: только цифры, 16 знаков, группы по 4", cl.input_value("#f-card") == "1231 2312 3123 1234", cl.input_value("#f-card"))
    cl.fill("#f-card", ""); cl.locator("#f-card").click(); cl.keyboard.type("4400430212344417", delay=10); cl.wait_for_selector("#recip-check .rprofile.danger")
    ok("номер, введённый руками: рейтинг получателя найден по банку и последним 4 цифрам", "11" in T(cl, "#recip-check .rm-bubble"), T(cl, "#recip-check")[:120])
    cl.locator("#recip-check .rp-how").click(); cl.wait_for_selector("#overlay .rating-sheet")
    ok("«Как считается рейтинг»: факторы и «Понятно»", cl.locator("#overlay .rf").count() == 3 and "Понятно" in ov())
    cl.locator("#overlay .btn-accent").click()
    cl.locator("#screen button", has_text="По телефону").click(); cl.wait_for_selector("#f-phone"); cl.locator("#f-phone").click(); cl.keyboard.type("8701abc5551202", delay=10)
    ok("телефон: только цифры, формат +7 701 555 12 02", cl.input_value("#f-phone") == "+7 701 555 12 02", cl.input_value("#f-phone"))
    cl.evaluate("go('home')")

    # KZ
    cl.evaluate("setLang('kk')"); cl.wait_for_timeout(500)
    kk = {}
    for s in ["home", "transfer", "loan", "cash", "deposit", "call", "history", "settings", "addContact", "profile"]:
        cl.evaluate(f"go('{s}')"); cl.wait_for_timeout(500 if s == "profile" else 150); kk[s] = cl.inner_text("#screen")
    ru_left = [s for s, txt in kk.items() if any(w in txt for w in ["Перевод", "Здравствуйте", "Сумма", "Доверенн", "Кредит", "Депозит «Сенім»", "Баланс", "История", "Подтверждает"])]
    ok("KZ: на экранах нет русских подписей интерфейса", not ru_left, str(ru_left))
    ok("KZ: плашка и вкладки", "өнімі емес" in cl.inner_text("#demo-tag") and "Аударымдар" in cl.inner_text("#tabbar"))
    cl.evaluate("setLang('ru')"); cl.wait_for_timeout(400)

    # ---- phone mode: widths and screenshots -------------------------------------------------------------
    for w in (360, 390, 430):
        ctx = br.new_context(viewport={"width": w, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True); track(ctx)
        p = ctx.new_page(); p.goto(BASE + "/client?c=1&mode=phone"); p.wait_for_selector("#tabbar .tab")
        bad = []
        for s in ["home", "transfer", "loan", "cash", "deposit", "call", "history", "settings", "addContact", "profile", "transfer"]:
            p.evaluate(f"go('{s}')"); p.wait_for_timeout(400 if s == "profile" else 120)
            if s == "transfer": p.evaluate("tpl('scam')"); p.wait_for_timeout(700)
            over = p.evaluate("""() => { const W = document.documentElement.clientWidth; const out = [];
                if (document.documentElement.scrollWidth > W) out.push('page');
                document.querySelectorAll('#phone *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && (r.right > W + 1 || r.left < -1)) out.push(e.className || e.tagName); });
                return [...new Set(out)].slice(0, 4); }""")
            if over: bad.append((s, over))
        frame = p.evaluate("[getComputedStyle(document.querySelector('.side-note')).display, document.querySelector('#phone').getBoundingClientRect().width, getComputedStyle(document.querySelector('.phone-notch')).display]")
        ok(f"режим телефона {w}px: без рамки и пульта, ничего не вылезает", not bad and frame[0] == "none" and frame[1] == w and frame[2] == "none", str(bad or frame))
        ctx.close()

    shots = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True); track(shots)
    p = shots.new_page(); p.goto(BASE + "/client?c=1&mode=phone"); p.wait_for_selector("#tabbar .tab")
    shot = lambda name: (p.wait_for_timeout(950), p.screenshot(path=str(OUT / name)))

    shot("01_home.png")
    p.evaluate("go('profile')"); p.wait_for_selector("#screen .rprofile"); shot("15_my_profile.png")
    p.evaluate("go('transfer')"); p.wait_for_timeout(200); p.evaluate("tpl('son')"); p.wait_for_function("document.querySelector('#recip-check').innerText.length > 5"); shot("16_transfer_safe_recipient.png")
    p.evaluate("go('transfer')"); p.wait_for_timeout(200); p.evaluate("tpl('scam')"); p.wait_for_function("document.querySelector('#recip-check').innerText.length > 5"); shot("02_transfer_rating.png")
    p.evaluate("showRatingInfo()"); shot("19_rating_sheet.png"); p.evaluate("closeOverlay()")
    p.evaluate("confirmTransfer()"); shot("03_transfer_confirm.png"); p.evaluate("closeOverlay()")
    p.evaluate("Object.assign(S.form, {mode:'card', bank:'Kaspi', card:'•••• •••• •••• 2469', amount:''}); render(); checkRecipient()"); p.wait_for_selector("#recip-check .rprofile.warn"); shot("20_transfer_caution.png")
    p.evaluate("phoneCall({caller:'+7 701 ••• 45 67', caller_kind:'unknown', minutes_ago:12}).then(()=>go('call'))"); p.wait_for_selector("#overlay .banner"); shot("04_call_warning.png")
    p.evaluate("dismissAlert('medium')"); shot("05_call_context.png")
    p.evaluate("go('transfer')"); p.wait_for_timeout(200); p.evaluate("tpl('scam')"); p.wait_for_timeout(500); p.evaluate("submitTransfer()")
    p.wait_for_function("document.querySelector('#overlay').innerText.includes('приостановлен')"); shot("06_transfer_paused.png")
    rel.reload(); rel.wait_for_load_state("networkidle"); rel.locator("button", has_text="Отклонить").first.click()
    p.wait_for_function("document.querySelector('#overlay').innerText.includes('Перевод отменён')"); shot("07_transfer_rejected.png")
    p.evaluate("closePaused(); endCall('end')"); p.wait_for_timeout(600)
    # account takeover (needs the presenter key in this context: open the key link once)
    kp = shots.new_page(); kp.goto(key_url); kp.wait_for_load_state("networkidle"); kp.close()
    p.reload(); p.wait_for_selector("#tabbar .tab")
    p.evaluate("newSession('win-chrome-9f', 'Windows ПК', 3)"); p.wait_for_selector("#screen .dna-banner.alarm"); shot("08_dna_new_device.png")
    p.evaluate("go('transfer')"); p.wait_for_timeout(200); p.evaluate("tpl('takeover')"); p.wait_for_timeout(500); p.evaluate("submitTransfer()")
    p.wait_for_function("document.querySelector('#overlay').innerText.includes('приостановлен')"); shot("11_takeover_paused.png")
    p.evaluate("closePaused()")
    p.evaluate("go('settings')"); shot("12_family_shield.png")
    p.evaluate("startCall(document.createElement('button')).then(()=>go('call'))"); p.wait_for_selector("#gauge")
    for _ in range(3):
        p.evaluate("api(`/api/calls/${S.call.id}/text`, {body:{text:'Служба безопасности банка: на вас оформляют кредит, срочно переведите деньги на безопасный счёт и продиктуйте код из смс'}})"); p.wait_for_timeout(900)
        if p.locator("#overlay .danger-screen").count(): break
    ok("красный экран при высоком риске", p.locator("#overlay .danger-screen").count() == 1)
    shot("13_red_screen.png")
    p.evaluate("setLang('kk')"); p.wait_for_timeout(500); shot("14_red_screen_kz.png")
    p.evaluate("setLang('ru')"); p.wait_for_timeout(300); p.evaluate("endCall('end')")
    # dark theme: switch on the home screen, kept after a reload
    p.evaluate("closeOverlay(); go('home')"); p.wait_for_timeout(500); p.locator(".theme-btn").click(); p.wait_for_timeout(300)
    bg = p.evaluate("getComputedStyle(document.querySelector('#phone')).backgroundColor")
    p.reload(); p.wait_for_selector("#tabbar .tab")
    ok("тёмная тема: включается кнопкой и сохраняется", bg == "rgb(11, 13, 12)" and p.evaluate("document.querySelector('#phone').classList.contains('dark')"), bg)
    shot("17_dark_home.png")
    p.evaluate("go('transfer')"); p.wait_for_timeout(200); p.evaluate("tpl('scam')"); p.wait_for_selector("#recip-check .rprofile"); shot("18_dark_transfer_rating.png")
    p.evaluate("go('settings')"); p.wait_for_timeout(200); p.locator("#screen .seg button", has_text="Светлая").click(); p.wait_for_timeout(300)
    ok("тёмная тема: обратно в светлую из «Щита»", not p.evaluate("document.querySelector('#phone').classList.contains('dark')"))

    ok("нет запросов к внешним доменам", not external, str(sorted(external))[:300])
    ok("нет ошибок в консоли", not errors, str(errors)[:300])
    reset(admin)
    br.close()

failed = [n for n, c, _ in log if not c]
print(f"\n{len(log) - len(failed)}/{len(log)} passed" + (f"; FAILED: {failed}" if failed else ""))
(OUT / "_e2e_result.json").write_text(json.dumps([{"check": n, "ok": c, "detail": d} for n, c, d in log], ensure_ascii=False, indent=1), encoding="utf-8")
