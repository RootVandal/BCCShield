import asyncio
import logging
import random
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from fastapi import Depends, FastAPI, Header, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app import seed as seed_mod
from app.antifraud import mock_center
from app.call_guard import analyzer, scenarios, stt
from app.call_guard import context as cctx
from app.config import BASE_DIR, settings
from app.db import SessionLocal, engine, get_db, upgrade_schema
from app.family import contacts, decoy, service, telegram_bot
from app.family.linking import ensure_strong_codes, transfer_client
from app.graph import scoring
from app.graph import service as graph_service
from app.graph.generator import SIGNAL_CARD
from app.models import Account, CallSession, Client, Loan, Transfer, TrustedContact
from app.risk.engine import find_or_create_recipient, resolve_recipient
from app.schemas import (AnswerIn, DnaFeedbackIn, OperationIn, SessionIn, TelecomSignalIn, CallStartIn, CallTextIn, ClientIn, ContactIn, DecisionIn, LanguageIn, LoanIn,
                         PhoneCallIn, RemoteAppIn, RulesIn, ScenarioIn, ShieldIn, SignalIn, SimulateSignalIn, TransferIn)
from app.dna import profile as dna_profile
from app.dna import scoring as dna_scoring
from app.dna import llm as dna_llm
from app.security import admin_key, admin_key_from_env, check_admin, check_init_data, is_local, relative_key
from app.ws import hub

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("bcc_shield")
STATIC = BASE_DIR / "static"

relative_alerts: list[dict] = []          # in-memory alert feed for the relative page
scenario_tasks: dict[int, asyncio.Task] = {}


async def cooling_loop():
    while True:
        await asyncio.sleep(2)
        try:
            with SessionLocal() as db:
                await service.tick(db)
                for call in db.query(CallSession).filter_by(status="active", source="phone").all():
                    await refresh_phone_call(db, call)  # minutes on the line add risk
        except Exception:
            log.exception("cooling tick failed")


async def background_activity():
    """Small everyday transfers from other demo clients so the analyst feed is alive (all low risk)."""
    rng = random.Random()
    while True:
        await asyncio.sleep(rng.uniform(12, 20))
        try:
            with SessionLocal() as db:
                clients = db.query(Client).filter(Client.id > 2, Client.balance > 50_000).all()
                if not clients:
                    continue
                c = rng.choice(clients)
                src = service.account_of(db, c)
                prev = [t.to_account_id for t in db.query(Transfer).filter_by(from_account_id=src.id, synthetic=True)]
                if not prev:
                    continue
                dst = db.get(Account, rng.choice(prev))
                await service.create_transfer(db, c, dst, float(rng.randrange(2_000, 25_000, 500)),
                                              {"fill_seconds": rng.uniform(12, 40)})
        except Exception:
            log.exception("background activity failed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not inspect(engine).has_table("clients"):
        log.info("База пуста — создаю демо-данные")
        seed_mod.seed()
    added = upgrade_schema()
    if added:
        log.info("База обновлена: добавлены поля %s", ", ".join(added))
    with SessionLocal() as db:
        if ensure_strong_codes(db):
            log.info("Коды привязки Telegram заменены на одноразовые")
        tc = next(iter(contacts.active_contacts(db, 1)), None)
    base = settings.public_url or f"http://localhost:{settings.port}"
    if settings.demo_open:
        log.warning("ВНИМАНИЕ: DEMO_OPEN — кнопки ведущего доступны всем")
    log.info("Ключ администратора демо%s: %s", " (из ADMIN_KEY)" if admin_key_from_env() else " (data/secrets.json)",
             admin_key())
    log.info("Аналитик с правами: %s/analyst?key=%s", base, admin_key())
    if tc:
        log.info("Ссылка доверенного лица: %s/relative?rk=%s", base, relative_key(tc.id))
    tasks = [asyncio.create_task(cooling_loop())]
    if settings.background_activity:
        tasks.append(asyncio.create_task(background_activity()))
    bot_task = await telegram_bot.start()
    log.info("BCC Shield (демо): http://localhost:%s  | LLM/STT: %s | Telegram: %s", settings.port,
             "on" if settings.llm_enabled else "off (keywords only)", "on" if bot_task else "off")
    yield
    for t in tasks:
        t.cancel()
    await telegram_bot.stop(bot_task)


app = FastAPI(title="BCC Shield (демо)", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

# Pages, scripts and styles carry no cache header of their own, so a browser that has been here before keeps old
# copies for days (heuristic caching) and can pair a new page with an old script. «no-cache» = keep the copy, but
# ask the server first (a cheap 304 by ETag). Fonts, vendor libraries and video never change: left as they are.
_LONG_LIVED = ("/static/fonts/", "/static/vendor/", "/static/video/", "/static/css/fonts")


@app.middleware("http")
async def revalidate_pages_and_assets(request, call_next):
    resp = await call_next(request)
    path = request.url.path
    is_asset = path.startswith("/static/") and not path.startswith(_LONG_LIVED)
    is_page = resp.headers.get("content-type", "").startswith("text/html")
    if (is_asset or is_page) and "cache-control" not in resp.headers:
        resp.headers["Cache-Control"] = "no-cache"
    return resp


def page(name: str):
    return lambda: FileResponse(STATIC / name)


for route, file in {"/": "index.html", "/client": "client.html", "/relative": "relative.html",
                    "/analyst": "analyst.html", "/tg": "tg.html", "/video": "video.html"}.items():
    app.get(route, include_in_schema=False)(page(file))


@app.get("/pitch", include_in_schema=False)
def pitch():
    """The pitch deck as a plain web page (arrows / swipe), with a PDF beside it."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/static/pitch/index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(STATIC / "favicon.svg", media_type="image/svg+xml")


@app.get("/manifest.webmanifest", include_in_schema=False)
def manifest():
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def service_worker():
    # served from the root so its scope covers /client (a worker's scope is limited to its own path)
    return FileResponse(STATIC / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@app.get("/api/qr", include_in_schema=False)
def qr(data: str):
    """Offline QR code (SVG), generated in-process — no external service. The caller passes the absolute URL to
    encode (e.g. the start page builds `<origin>/client?mode=phone`), so the code always points at this demo."""
    from fastapi.responses import Response
    import qrcode
    import qrcode.image.svg

    data = data.strip()[:512]
    if not (data.startswith("http://") or data.startswith("https://")):
        raise HTTPException(400, "data должен быть http(s)-ссылкой")
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    from io import BytesIO
    buf = BytesIO()
    img.save(buf)
    return Response(buf.getvalue(), media_type="image/svg+xml", headers={"Cache-Control": "no-cache"})


def get_client(db: Session, client_id: int) -> Client:
    c = db.get(Client, client_id)
    if not c:
        raise HTTPException(404, "Клиент не найден")
    return c


def bad_request(e: Exception):
    raise HTTPException(400, str(e))


# --- general -----------------------------------------------------------------------------------------
@app.get("/api/config")
def config():
    return {"llm_enabled": settings.llm_enabled, "stt_enabled": settings.llm_enabled,
            "telegram_enabled": telegram_bot.bot is not None, "telegram_bot_username": telegram_bot.bot_username,
            "cooling_seconds": settings.cooling_seconds,
            "demo_client_id": 1}


@app.post("/api/demo/reset", dependencies=[Depends(check_admin)])
async def reset_demo():
    for t in scenario_tasks.values():
        t.cancel()
    scenario_tasks.clear()
    relative_alerts.clear()
    analyzer.clear_all()
    info = await asyncio.to_thread(seed_mod.seed)
    await hub.broadcast("reset", {})
    return info


@app.get("/api/demo/links", dependencies=[Depends(check_admin)])
def demo_links(client_id: int = 1, db: Session = Depends(get_db)):
    """Personal links for the presenter: shown on the start page only to admin / localhost."""
    tc = next(iter(contacts.active_contacts(db, client_id)), None)
    return {"relative": f"/relative?rk={relative_key(tc.id)}" if tc else "/relative",
            "analyst": f"/analyst?key={admin_key()}"}


# --- who is calling: trusted contact (web key or Telegram Mini App) ---------------------------------------------
def relative_ident(x_relative_key: str | None = Header(default=None),
                   x_telegram_init_data: str | None = Header(default=None),
                   db: Session = Depends(get_db)) -> list[TrustedContact]:
    """Active trusted contacts the caller proves to be: a personal ?rk= key, or a signed Telegram Mini App session."""
    tc = contacts.by_key(db, x_relative_key)
    if tc:
        return [tc]
    user = check_init_data(x_telegram_init_data, settings.telegram_bot_token)
    return contacts.by_chat(db, user["id"]) if user else []


def acting_for(ident: list[TrustedContact], client_id: int | None) -> TrustedContact:
    me = next((c for c in ident if c.client_id == client_id), None)
    if not me:
        raise HTTPException(403, "Это действие доступно только доверенному лицу этого клиента: откройте кабинет по "
                                 "личной ссылке (?rk=…) или из Telegram-бота.")
    return me


def relative_or_admin(request: Request, ident: list[TrustedContact], client_id: int, ak: str | None) -> str:
    me = next((c for c in ident if c.client_id == client_id), None)
    if me:
        return f"relative:{me.id}"
    check_admin(request, ak)
    return "admin"


@app.get("/api/metrics")
def get_metrics(db: Session = Depends(get_db)):
    return service.metrics(db)


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await hub.connect(ws)
    try:
        while True:
            await ws.receive_text()  # keepalive pings from the page
    except WebSocketDisconnect:
        hub.disconnect(ws)


# --- client ------------------------------------------------------------------------------------------
@app.get("/api/clients")
def list_clients(db: Session = Depends(get_db)):
    return [service.client_state(db, c) for c in db.query(Client).all()]


@app.get("/api/clients/{client_id}")
def client_info(client_id: int, db: Session = Depends(get_db)):
    return service.client_state(db, get_client(db, client_id))


MAX_DEMO_CLIENTS = 40


@app.post("/api/clients")
async def create_client(body: ClientIn, db: Session = Depends(get_db)):
    """A fresh demo account to show onboarding: no trusted contacts yet, shield on."""
    if db.query(Client).count() >= MAX_DEMO_CLIENTS + 10:
        raise HTTPException(429, "Слишком много демо-аккаунтов. Нажмите «Сбросить демо».")
    from app.graph.generator import mask

    used = {a.card_mask for a in db.query(Account.card_mask)}
    last4 = next(f"{n:04d}" for n in random.sample(range(1000, 9999), 200) if mask(f"{n:04d}") not in used)
    digits = contacts.digits(body.phone)
    phone = "+7" + (digits if len(digits) == 10 else f"70{random.randint(0, 9)}{random.randint(1000000, 9999999)}")
    if db.query(Client).filter_by(phone=phone).first():
        raise HTTPException(400, "Клиент с таким номером уже есть")
    c = Client(name=body.name.strip(), age=body.age, phone=phone, balance=body.balance, language="ru",
               shield_enabled=True)
    db.add(c)
    db.flush()
    db.add(Account(client_id=c.id, owner_name=c.name, bank="BCC", card_mask=mask(last4), card_key=f"bcc:{last4}"))
    db.commit()
    await service.push_client(db, c)
    return service.client_state(db, c)


@app.get("/api/clients/{client_id}/contacts")
def client_contacts(client_id: int, db: Session = Depends(get_db)):
    return [contacts.serialize(tc, with_code=True) for tc in contacts.contacts_of(db, get_client(db, client_id).id)]


@app.post("/api/clients/{client_id}/contacts")
async def add_contact(client_id: int, body: ContactIn, db: Session = Depends(get_db)):
    c = get_client(db, client_id)
    try:
        tc = contacts.add_contact(db, c, body.name, body.relation, body.phone, body.model_dump())
    except ValueError as e:
        bad_request(e)
    if tc.status == "approval":
        await telegram_bot.notify_contact_request(db, c, tc)
    await hub.broadcast("contacts_changed", {"client_id": c.id})
    await service.push_client(db, c)
    return contacts.serialize(tc, with_code=True)


def get_contact(db: Session, contact_id: int) -> TrustedContact:
    tc = db.get(TrustedContact, contact_id)
    if not tc:
        raise HTTPException(404, "Доверенное лицо не найдено")
    return tc


@app.delete("/api/clients/{client_id}/contacts/{contact_id}")
async def delete_contact(client_id: int, contact_id: int, request: Request, db: Session = Depends(get_db),
                         ident: list = Depends(relative_ident), x_admin_key: str | None = Header(default=None)):
    """Cancelling an open invitation is free; removing an active trusted contact needs a trusted contact."""
    c, tc = get_client(db, client_id), get_contact(db, contact_id)
    if tc.client_id != c.id or tc.status not in contacts.LIVE:
        raise HTTPException(404, "Доверенное лицо не найдено")
    if tc.status == "active":
        relative_or_admin(request, ident, c.id, x_admin_key)
    contacts.remove(db, tc)
    await hub.broadcast("contacts_changed", {"client_id": c.id})
    await service.push_client(db, c)
    return {"status": tc.status}


@app.patch("/api/contacts/{contact_id}/rules")
async def contact_rules(contact_id: int, body: RulesIn, db: Session = Depends(get_db), ident: list = Depends(relative_ident)):
    tc = get_contact(db, contact_id)
    by_relative = any(x.client_id == tc.client_id for x in ident)
    try:
        contacts.update_rules(db, tc, body.model_dump(exclude_none=True), by_relative)
    except PermissionError as e:
        raise HTTPException(403, str(e))
    client = db.get(Client, tc.client_id)
    await service.push_client(db, client)
    return contacts.serialize(tc)


@app.post("/api/contacts/{contact_id}/decision")
async def contact_decision(contact_id: int, body: DecisionIn, db: Session = Depends(get_db),
                           ident: list = Depends(relative_ident)):
    """An active trusted contact allows (or not) adding one more."""
    tc = get_contact(db, contact_id)
    me = acting_for(ident, tc.client_id)
    if me.id == tc.id:
        raise HTTPException(403, "Нельзя одобрить самого себя")
    try:
        contacts.decide_addition(db, tc, body.decision)
    except ValueError as e:
        bad_request(e)
    await hub.broadcast("contacts_changed", {"client_id": tc.client_id})
    await service.push_client(db, db.get(Client, tc.client_id))
    return contacts.serialize(tc)


@app.get("/api/invites/{code}")
def invite_info(code: str, db: Session = Depends(get_db)):
    tc = db.query(TrustedContact).filter_by(link_code=code.strip().upper()).first()
    if not tc or tc.status not in ("invited", "approval", "active"):
        raise HTTPException(404, "Приглашение не найдено или уже недействительно")
    client = db.get(Client, tc.client_id)
    return {"client": client.name, "contact": contacts.serialize(tc), "bot": telegram_bot.bot_username,
            "accepted": tc.status == "active"}


@app.post("/api/invites/{code}/accept", dependencies=[Depends(check_admin)])
async def invite_accept_web(code: str, db: Session = Depends(get_db)):
    """Demo without Telegram: the presenter accepts the invitation in the browser (localhost or admin key).
    Real people accept in Telegram, where their phone number is verified."""
    tc = db.query(TrustedContact).filter_by(link_code=code.strip().upper()).first()
    if not tc:
        raise HTTPException(404, "Приглашение не найдено")
    try:
        contacts.accept(db, tc, None)
    except ValueError as e:
        bad_request(e)
    await hub.broadcast("contacts_changed", {"client_id": tc.client_id})
    await service.push_client(db, db.get(Client, tc.client_id))
    return {"relative": f"/relative?rk={relative_key(tc.id)}", "contact": contacts.serialize(tc)}


@app.post("/api/clients/{client_id}/language")
async def set_language(client_id: int, body: LanguageIn, db: Session = Depends(get_db)):
    c = get_client(db, client_id)
    c.language = body.language
    db.commit()
    await service.push_client(db, c)
    return {"language": c.language}


@app.post("/api/clients/{client_id}/shield")
async def set_shield(client_id: int, body: ShieldIn, db: Session = Depends(get_db)):
    """Turning the shield ON is instant; turning it OFF needs the trusted contact (anti-coercion)."""
    c = get_client(db, client_id)
    if body.enabled:
        c.shield_enabled = True
        db.commit()
        await service.push_client(db, c)
        return {"status": "enabled"}
    people = contacts.active_contacts(db, c.id)
    if not people:  # nobody to ask yet: the shield protects only through cooling, switching it off is allowed
        c.shield_enabled, c.protection_mode = False, "off"
        db.commit()
        await service.push_client(db, c)
        return {"status": "disabled"}
    await hub.broadcast("shield_off_request", {"client_id": c.id, "client": c.name, "at": datetime.now()})
    await telegram_bot.notify_decision(db, c, f"🔓 {c.name} хочет отключить семейный щит. Разрешить можно в кабинете "
                                              "доверенного лица. Если вас об этом не предупреждали — позвоните ей.")
    names = ", ".join(f"{p.name} ({p.relation})" for p in people)
    return {"status": "pending", "message": f"Отключение щита требует подтверждения: {names}. "
                                             "Так мошенник не сможет уговорить вас выключить защиту."}


@app.post("/api/clients/{client_id}/shield/confirm-off")
async def confirm_shield_off(client_id: int, db: Session = Depends(get_db), ident: list = Depends(relative_ident)):
    """Only a trusted contact can switch the shield off (a scammer on the client's phone cannot)."""
    c = get_client(db, client_id)
    acting_for(ident, c.id)
    c.shield_enabled, c.protection_mode = False, "off"
    db.commit()
    await service.push_client(db, c)
    return {"status": "disabled"}


@app.post("/api/clients/{client_id}/protection/off")
async def protection_off(client_id: int, request: Request, db: Session = Depends(get_db),
                         ident: list = Depends(relative_ident), x_admin_key: str | None = Header(default=None)):
    c = get_client(db, client_id)
    relative_or_admin(request, ident, c.id, x_admin_key)
    c.protection_mode = "off"
    db.commit()
    await service.push_client(db, c)
    return {"protection_mode": "off"}


@app.get("/api/clients/{client_id}/transfers")
def client_transfers(client_id: int, db: Session = Depends(get_db)):
    acc = service.account_of(db, get_client(db, client_id))
    rows = (db.query(Transfer).filter((Transfer.from_account_id == acc.id) | (Transfer.to_account_id == acc.id))
            .order_by(Transfer.created_at.desc()).limit(40).all())
    return [{**service.serialize_transfer(db, t), "direction": "out" if t.from_account_id == acc.id else "in"}
            for t in rows]


@app.post("/api/clients/{client_id}/loans")
async def take_loan(client_id: int, body: LoanIn, db: Session = Depends(get_db)):
    loan = await service.take_loan(db, get_client(db, client_id), body.amount)
    return service.serialize_loan(loan)


@app.post("/api/loans/{loan_id}/decision")
async def loan_decision(loan_id: int, body: DecisionIn, db: Session = Depends(get_db), ident: list = Depends(relative_ident)):
    loan = db.get(Loan, loan_id) or bad_request(ValueError("Заявка не найдена"))
    me = acting_for(ident, loan.client_id)
    try:
        return service.serialize_loan(await service.decide_loan(db, loan, body.decision, by=f"relative:{me.id}"))
    except ValueError as e:
        bad_request(e)


@app.post("/api/clients/{client_id}/transfers")
async def make_transfer(client_id: int, body: TransferIn, db: Session = Depends(get_db)):
    c = get_client(db, client_id)
    try:
        to_acc = find_or_create_recipient(db, body.bank, body.card, body.phone)
        res = await service.create_transfer(db, c, to_acc, body.amount, body.behavior,
                                            body.answers.model_dump() if body.answers else None)
        if res["action"] == "decoy":  # the son's cabinet shows it next to the call alerts
            tr = res["transfer"]
            alert = {"id": len(relative_alerts) + 1, "client_id": c.id, "client": c.name, "phone": c.phone,
                     "scheme": {"ru": "приманка", "kk": "жем"}, "risk": 1.0, "level": "high", "call_id": None,
                     "at": datetime.now(), "relation": None, "source": "decoy", "app": c.remote_app,
                     "summary": {"ru": f"{tr['to']['bank']} {tr['to']['card']} · {int(tr['amount']):,} ₸".replace(",", " ")},
                     "cards": res["cards_caught"], "fate": decoy.fate(to_acc)}
            relative_alerts.append(alert)
            await hub.broadcast("relative_alert", alert)
        return res
    except ValueError as e:
        db.rollback()
        bad_request(e)


@app.post("/api/clients/{client_id}/operations")
async def make_operation(client_id: int, body: OperationIn, db: Session = Depends(get_db)):
    """Cash withdrawal / early deposit closure through the same risk engine and family confirmation."""
    c = get_client(db, client_id)
    try:
        return await service.create_operation(db, c, body.kind, body.amount, body.behavior,
                                              body.answers.model_dump() if body.answers else None)
    except ValueError as e:
        db.rollback()
        bad_request(e)


@app.post("/api/clients/{client_id}/telecom-signal", dependencies=[Depends(check_admin)])
async def telecom_signal(client_id: int, body: TelecomSignalIn | None = None, db: Session = Depends(get_db)):
    """Demo stub for the National Bank's «Телеком Антифрод» pilot: the operator flags a suspicious call."""
    c = get_client(db, client_id)
    res = await service.telecom_signal(db, c, (body or TelecomSignalIn()).minutes)
    tc = next(iter(contacts.active_contacts(db, c.id)), None)
    alert = {"id": len(relative_alerts) + 1, "client_id": c.id, "client": c.name, "phone": c.phone,
             "scheme": {"ru": "сигнал оператора связи", "kk": "байланыс операторының сигналы"}, "risk": 0.9,
             "call_id": None, "at": datetime.now(), "relation": tc.relation if tc else None, "source": "telecom"}
    relative_alerts.append(alert)
    await hub.broadcast("relative_alert", alert)
    await hub.broadcast("metrics", service.metrics(db))
    return res


@app.post("/api/clients/{client_id}/session", dependencies=[Depends(check_admin)])
async def new_session(client_id: int, body: SessionIn, db: Session = Depends(get_db)):
    """Demo stub for BCC Fraud DNA: the client's bank app reports a login from a device at a given hour. Used to
    stage an account takeover (a new device at night) without a phone call. In production the device fingerprint
    and the clock come from the app itself."""
    c = get_client(db, client_id)
    c.device_id = body.device.strip()
    c.session_hour = body.hour
    db.commit()
    prof = dna_profile.as_dict(db, dna_profile.get(db, c.id))
    new_device = not any(d["device_id"] == c.device_id for d in prof["devices"])
    name = body.name or ("новое устройство" if new_device else c.device_id)
    when = f"{body.hour:02d}:00" if body.hour is not None else "сейчас"
    if new_device:
        tc = next(iter(contacts.active_contacts(db, c.id)), None)
        alert = {"id": len(relative_alerts) + 1, "client_id": c.id, "client": c.name, "phone": c.phone,
                 "scheme": {"ru": "вход с нового устройства", "kk": "жаңа құрылғыдан кіру"}, "risk": 0.8,
                 "level": "medium", "call_id": None, "at": datetime.now(), "relation": tc.relation if tc else None,
                 "source": "session", "summary": {"ru": f"{name} · {when}", "kk": f"{name} · {when}"}}
        relative_alerts.append(alert)
        await hub.broadcast("relative_alert", alert)
        await telegram_bot.notify_call_alert(db, c, f"вход в банк с нового устройства ({name}), {when}")
    await service.push_client(db, c)
    return {"device_id": c.device_id, "session_hour": c.session_hour, "new_device": new_device}


def _last_real_transfer(db: Session, c: Client) -> Transfer | None:
    acc = service.account_of(db, c)
    return ((db.query(Transfer).filter(Transfer.from_account_id == acc.id, Transfer.synthetic.is_(False))
             .order_by(Transfer.id.desc()).first()) if acc else None)


dna_feedback: list[dict] = []  # analyst feedback log (does not change the model)


@app.get("/api/clients/{client_id}/dna")
def client_dna(client_id: int, db: Session = Depends(get_db)):
    """Unified BCC Fraud DNA card: both layers («Почерк» + «Денежный след»), likely role and the profile.
    Backwards-compatible: the old fields (profile, last_transfer, device_id, session_hour) are still present."""
    c = get_client(db, client_id)
    last = _last_real_transfer(db, c)
    card = dna_scoring.fraud_dna(db, c, last_transfer=last)
    return {**card, "last_transfer": service.serialize_transfer(db, last) if last else None,
            "device_id": c.device_id, "session_hour": c.session_hour}


@app.get("/api/recipient-dna")
def recipient_dna(bank: str = "BCC", card: str | None = None, phone: str | None = None, db: Session = Depends(get_db)):
    """Fraud DNA safety rating of a transfer destination, shown to the sender on the transfer screen as they enter
    the recipient. Read-only: it never creates the account. A protective signal about the account, not a dump of
    the owner's data; for a card of another bank the data is partial and labelled so."""
    try:
        acc = resolve_recipient(db, bank, card, phone)
    except Exception:
        acc = None
    return dna_scoring.recipient_rating(db, acc)


@app.get("/api/dna/ranking")
def dna_ranking(db: Session = Depends(get_db)):
    """Clients ranked by Fraud DNA risk, with the likely role and both indices (analyst triage list)."""
    rows = []
    for c in db.query(Client).all():
        card = dna_scoring.fraud_dna(db, c, last_transfer=_last_real_transfer(db, c))
        rows.append({"client_id": c.id, "name": c.name, "age": c.age, "role": card["role"],
                     "handwriting_index": card["handwriting_index"], "money_trail_index": card["money_trail_index"],
                     "money_trail_level": card["money_trail_level"],
                     "top_reason": (card["money_trail"]["reasons"][0]["ru"] if card["money_trail"]["reasons"] else None)})
    rows.sort(key=lambda r: (-(r["money_trail_index"] or 0), -(r["handwriting_index"] or 0)))
    return rows


@app.post("/api/clients/{client_id}/dna/ai", dependencies=[Depends(check_admin)])
async def client_dna_ai(client_id: int, db: Session = Depends(get_db)):
    """AI opinion over the whole Fraud DNA profile. Shown as «мнение ИИ», never changes the score. Needs an
    OpenAI key; without it the rules still stand and this returns available=false."""
    c = get_client(db, client_id)
    card = dna_scoring.fraud_dna(db, c, last_transfer=_last_real_transfer(db, c))
    opinion = await dna_llm.analyze(card)
    return {"available": opinion is not None, "opinion": opinion,
            "note": None if opinion else "ИИ-разбор недоступен без OPENAI_API_KEY — правила работают и без него"}


@app.post("/api/clients/{client_id}/dna/feedback", dependencies=[Depends(check_admin)])
def client_dna_feedback(client_id: int, body: DnaFeedbackIn, db: Session = Depends(get_db)):
    """Analyst feedback on a Fraud DNA assessment. Recorded for review; it does not auto-change the score."""
    c = get_client(db, client_id)
    entry = {"client_id": c.id, "label": body.label, "note": body.note, "at": datetime.now()}
    dna_feedback.append(entry)
    return {"recorded": True, "count": sum(1 for f in dna_feedback if f["client_id"] == c.id)}


@app.get("/api/transfers/{transfer_id}/dna")
def transfer_dna(transfer_id: int, db: Session = Depends(get_db)):
    """The BCC Fraud DNA table of one operation: parameter / usual / now / anomaly."""
    t = db.get(Transfer, transfer_id) or bad_request(ValueError("Перевод не найден"))
    return (t.context or {}).get("dna") or {"enough_history": False, "rows": [], "index": None,
                                            "note": {"ru": "Нет данных цифрового почерка для этой операции",
                                                     "kk": "Бұл операция бойынша цифрлық қолтаңба дерегі жоқ"}}


_eval_cache: dict = {}


@app.get("/api/eval")
def recognition_quality():
    """Honest numbers: the keyword layer run over a set of ordinary and scam conversations (app/eval.py)."""
    if "data" not in _eval_cache:
        try:
            from app import eval as quality
        except ImportError:
            raise HTTPException(404, "Набор для замера ещё не добавлен")
        _eval_cache["data"] = quality.evaluate()
    return _eval_cache["data"]


@app.get("/api/clients/{client_id}/bank-call-check")
def bank_call_check(client_id: int):
    # Stub: in production this would query the bank's outbound-call registry.
    return {"bank_calling": False,
            "ru": "🔴 Банк ЦентрКредит вам сейчас НЕ звонит. Положите трубку.",
            "kk": "🔴 ЦентрКредит банкі сізге қазір қоңырау шалмайды. Тұтқаны қойыңыз."}


# --- transfers / relative ----------------------------------------------------------------------------
@app.get("/api/transfers")
def live_transfers(limit: int = 60, db: Session = Depends(get_db)):
    rows = db.query(Transfer).filter(Transfer.synthetic.is_(False)).order_by(Transfer.id.desc()).limit(limit).all()
    return [service.serialize_transfer(db, t) for t in rows]


@app.get("/api/transfers/{transfer_id}")
def transfer_detail(transfer_id: int, db: Session = Depends(get_db)):
    t = db.get(Transfer, transfer_id) or bad_request(ValueError("Перевод не найден"))
    return service.serialize_transfer(db, t)


@app.post("/api/transfers/{transfer_id}/decision")
async def transfer_decision(transfer_id: int, body: DecisionIn, db: Session = Depends(get_db),
                            ident: list = Depends(relative_ident)):
    """Approve / reject a paused transfer. Only a trusted contact of the sender may do this."""
    t = db.get(Transfer, transfer_id) or bad_request(ValueError("Перевод не найден"))
    me = acting_for(ident, transfer_client(db, t))
    try:
        return await service.decide(db, t, body.decision, by=f"relative:{me.id}")
    except ValueError as e:
        bad_request(e)


@app.post("/api/transfers/{transfer_id}/false-positive", dependencies=[Depends(check_admin)])
async def false_positive(transfer_id: int, db: Session = Depends(get_db)):
    t = db.get(Transfer, transfer_id) or bad_request(ValueError("Перевод не найден"))
    t.false_positive = True
    db.commit()
    if t.status in service.PAUSED:
        await service.complete(db, t, "analyst_false_positive")
    else:
        await service.push_transfer(db, t)
    return service.serialize_transfer(db, t)


@app.post("/api/cooling/fast-forward", dependencies=[Depends(check_admin)])
async def fast_forward(db: Session = Depends(get_db)):
    return {"released": await service.fast_forward(db)}


def ward(db: Session, me: TrustedContact) -> dict:
    """Everything a trusted contact sees about the person they protect: every transfer, open requests, rules."""
    c = db.get(Client, me.client_id)
    state = service.client_state(db, c)
    people = contacts.contacts_of(db, c.id)
    state["contacts"] = [contacts.serialize(p) for p in people]  # no invitation codes for relatives
    state["trusted_contact"] = contacts.serialize(me)
    state.pop("pending_loans", None)
    acc = service.account_of(db, c)
    rows = (db.query(Transfer).filter((Transfer.from_account_id == acc.id) | (Transfer.to_account_id == acc.id))
            .order_by(Transfer.created_at.desc()).limit(40).all())
    feed = [{**service.serialize_transfer(db, t), "direction": "out" if t.from_account_id == acc.id else "in"} for t in rows]
    return {
        "me": contacts.serialize(me),
        "client": state,
        "transfers": feed,
        "pending": {
            "transfers": [t for t in feed if t["status"] in service.PAUSED],
            "loans": [service.serialize_loan(l) for l in db.query(Loan).filter_by(client_id=c.id, status="pending_relative")],
            "contacts": [contacts.serialize(p) for p in people if p.status == "approval" and p.id != me.id],
        },
        "alerts": [a for a in relative_alerts if a["client_id"] == c.id][-10:],
    }


@app.get("/api/relative/me")
def relative_me(db: Session = Depends(get_db), ident: list = Depends(relative_ident)):
    if not ident:
        raise HTTPException(403, "Откройте кабинет по личной ссылке доверенного лица или из Telegram-бота")
    return {"wards": [ward(db, me) for me in ident], "telegram_bot": telegram_bot.bot_username}


# --- calls -------------------------------------------------------------------------------------------
def get_call(db: Session, call_id: int) -> CallSession:
    call = db.get(CallSession, call_id)
    if not call:
        raise HTTPException(404, "Звонок не найден")
    return call


@app.get("/api/scenarios")
def list_scenarios():
    return scenarios.list_scenarios()


@app.get("/api/calls/active")
def active_calls(db: Session = Depends(get_db)):
    return [analyzer.call_snapshot(c, db.get(Client, c.client_id)) for c in db.query(CallSession).filter_by(status="active")]


@app.post("/api/calls")
async def start_call(body: CallStartIn, db: Session = Depends(get_db)):
    c = get_client(db, body.client_id)
    call = db.query(CallSession).filter_by(client_id=c.id, status="active").first()
    if not call:
        call = CallSession(client_id=c.id)
        db.add(call)
        db.commit()
    snap = analyzer.call_snapshot(call, c)
    await hub.broadcast("call_started", snap)
    await service.push_client(db, c)
    return snap


async def handle_text(db: Session, call: CallSession, text: str, source: str) -> dict:
    if call.status != "active":
        raise HTTPException(409, "Звонок уже завершён")
    event = await analyzer.process_text(db, call, text, source)
    await after_risk(db, call, event)
    return event


async def after_risk(db: Session, call: CallSession, event: dict):
    """Broadcast a new call risk; tell the family when a threshold is crossed for the first time."""
    await hub.broadcast("call_update", event)
    client = db.get(Client, call.client_id)
    trig = event["triggered"]
    phone = event.get("phone")
    heard = (event.get("speech_risk") or 0) >= analyzer.HIGH
    # The family is called on «high», or already on «medium» when the phone itself says the client is on a long
    # call with a stranger and has opened the bank app: that is the moment Kaspi's trusted contact never sees.
    level = "high" if "high" in trig else "medium" if ("medium" in trig and phone) else None
    if level:
        tc = next(iter(contacts.active_contacts(db, client.id)), None)
        scheme = event.get("scheme_label") or {"ru": "подозрительный звонок", "kk": "күдікті қоңырау"}
        alert = {"id": len(relative_alerts) + 1, "client_id": client.id, "client": client.name,
                 "phone": client.phone, "scheme": scheme, "risk": event["risk"], "level": level,
                 "call_id": call.id, "at": datetime.now(), "relation": tc.relation if tc else None,
                 "source": "speech" if heard or not phone else "phone",
                 "summary": phone["summary"] if phone else None}
        relative_alerts.append(alert)
        await hub.broadcast("relative_alert", alert)
        if alert["source"] == "speech":
            await telegram_bot.notify_call_alert(db, client, scheme["ru"])
        else:
            await telegram_bot.notify_call_context(db, client, phone["summary"]["ru"], level)
    if trig:
        await service.push_client(db, client)
        await hub.broadcast("metrics", service.metrics(db))


async def refresh_phone_call(db: Session, call: CallSession, force: bool = False) -> dict | None:
    """Recompute the context risk of a phone call (it grows with the minutes on the line)."""
    client = db.get(Client, call.client_id)
    ctx = cctx.risk(call, client)
    if not force and abs(ctx - (call.context_risk or 0)) < 1e-6:
        return None
    call.context_risk = ctx
    st = analyzer.get_state(call.id)
    event = analyzer.apply_risk(db, call, client, cctx.combine(ctx, call.speech_risk or 0))
    if call.speech_risk:
        scheme = (call.llm_verdict or {}).get("scheme") or analyzer.guess_scheme(st.categories)
        event["scheme_label"] = analyzer.SCHEME_LABELS.get(scheme, analyzer.SCHEME_LABELS["other"])
    await after_risk(db, call, event)
    return event


def active_call(db: Session, client_id: int) -> CallSession | None:
    return (db.query(CallSession).filter_by(client_id=client_id, status="active")
            .order_by(CallSession.started_at.desc()).first())


@app.post("/api/clients/{client_id}/phone-call")
async def phone_call(client_id: int, body: PhoneCallIn, db: Session = Depends(get_db)):
    """The bank app reports a phone call it observed through CallKit / TelephonyCallback. No audio, no recording:
    only that a call is on, who the caller is relative to the contacts, and for how long."""
    c = get_client(db, client_id)
    call = active_call(db, c.id)
    if body.state == "end":
        if call:
            return await end_call(call.id, AnswerIn(outcome="ended"), db)
        return {"status": "no_call"}
    if call:  # a new call replaces the old one (the demo switches between callers)
        await end_call(call.id, AnswerIn(outcome="replaced"), db)
    call = CallSession(client_id=c.id, source="phone", caller=body.caller or "", caller_kind=body.caller_kind,
                       incoming=body.incoming, started_at=datetime.now() - timedelta(minutes=body.minutes_ago))
    db.add(call)
    db.commit()
    snap = analyzer.call_snapshot(call, c)
    await hub.broadcast("call_started", snap)
    await refresh_phone_call(db, call, force=True)
    await service.push_client(db, c)
    return analyzer.call_snapshot(call, c)


@app.post("/api/clients/{client_id}/remote-access")
async def remote_access(client_id: int, body: RemoteAppIn, db: Session = Depends(get_db)):
    """The bank app found a remote-access app running (Android: installed packages / accessibility services)."""
    c = get_client(db, client_id)
    c.remote_app = (body.app or "").strip() or None
    db.commit()
    await service.push_client(db, c)  # the screen learns it is watched before any new alarm reaches it
    call = active_call(db, c.id)
    if call and call.source == "phone":
        await refresh_phone_call(db, call, force=True)
    revealed = None if c.remote_app else await decoy.reveal(db, c)  # nobody else sees the screen: the truth
    await service.push_client(db, c)
    await hub.broadcast("metrics", service.metrics(db))
    return {"remote_app": c.remote_app, "revealed": revealed}


@app.post("/api/calls/{call_id}/text")
async def call_text(call_id: int, body: CallTextIn, db: Session = Depends(get_db)):
    return await handle_text(db, get_call(db, call_id), body.text, "manual")


@app.post("/api/calls/{call_id}/audio")
async def call_audio(call_id: int, file: UploadFile, db: Session = Depends(get_db)):
    call = get_call(db, call_id)
    data = await file.read()
    if len(data) < 1500:
        return {"skipped": True, "reason": "empty chunk"}
    try:
        text = await stt.transcribe(data, file.filename or "chunk.webm")
    except stt.STTUnavailable as e:
        raise HTTPException(503, str(e))
    if not text:
        return {"skipped": True, "reason": "silence"}
    return await handle_text(db, call, text, "mic")


async def run_scenario(call_id: int, name: str):
    data = scenarios.load_scenario(name)
    await hub.broadcast("scenario", {"call_id": call_id, "name": name, "title": data["title"], "state": "started"})
    for line in data["lines"]:
        await asyncio.sleep(settings.scenario_delay)
        with SessionLocal() as db:
            call = db.get(CallSession, call_id)
            if not call or call.status != "active":
                return
            await handle_text(db, call, line, "scenario")
    await hub.broadcast("scenario", {"call_id": call_id, "name": name, "state": "finished"})


@app.post("/api/calls/{call_id}/scenario")
async def call_scenario(call_id: int, body: ScenarioIn, db: Session = Depends(get_db)):
    get_call(db, call_id)
    try:
        scenarios.load_scenario(body.name)
    except KeyError:
        raise HTTPException(404, "Сценарий не найден")
    if call_id in scenario_tasks:
        scenario_tasks[call_id].cancel()
    scenario_tasks[call_id] = asyncio.create_task(run_scenario(call_id, body.name))
    return {"started": body.name}


@app.post("/api/calls/{call_id}/end")
async def end_call(call_id: int, body: AnswerIn | None = None, db: Session = Depends(get_db)):
    call = get_call(db, call_id)
    if call_id in scenario_tasks:
        scenario_tasks.pop(call_id).cancel()
    call.status, call.ended_at = "ended", datetime.now()
    db.commit()
    analyzer.drop_state(call_id)  # forget transcript fragments
    snap = analyzer.call_snapshot(call)
    snap["outcome"] = body.outcome if body else "ended"
    await hub.broadcast("call_ended", snap)
    await service.push_client(db, db.get(Client, call.client_id))
    await hub.broadcast("metrics", service.metrics(db))
    return snap


# --- graph / analyst ---------------------------------------------------------------------------------
@app.get("/api/graph")
def graph(min_risk: float = 40, db: Session = Depends(get_db)):
    return graph_service.graph_view(db, min_risk)


@app.get("/api/graph/account/{account_id}")
def graph_account(account_id: int, db: Session = Depends(get_db)):
    if not db.get(Account, account_id):
        raise HTTPException(404, "Счёт не найден")
    return graph_service.account_detail(db, account_id)


@app.get("/api/graph/chain/{account_id}")
def graph_chain(account_id: int, db: Session = Depends(get_db)):
    return graph_service.chain(db, account_id)


@app.post("/api/graph/recompute", dependencies=[Depends(check_admin)])
async def graph_recompute(db: Session = Depends(get_db)):
    m = scoring.compute(db)
    await hub.broadcast("graph_updated", {})
    return m


@app.post("/api/accounts/{account_id}/freeze", dependencies=[Depends(check_admin)])
async def freeze_account(account_id: int, db: Session = Depends(get_db)):
    a = db.get(Account, account_id) or bad_request(ValueError("Счёт не найден"))
    a.flags = {**(a.flags or {}), "frozen": True, "confirmed_drop": True}
    db.commit()
    scoring.compute(db)
    await hub.broadcast("graph_updated", {"focus": a.id, "reason": "frozen"})
    await hub.broadcast("metrics", service.metrics(db))
    return {"frozen": True}


@app.post("/api/antifraud/signal", dependencies=[Depends(check_admin)])
async def antifraud_signal(body: SignalIn, db: Session = Depends(get_db)):
    a = db.get(Account, body.account_id) or bad_request(ValueError("Счёт не найден"))
    sig = mock_center.send_signal(db, a, body.reason)
    data = mock_center.serialize(db, sig)
    await hub.broadcast("antifraud_signal", data)
    return data


@app.get("/api/antifraud/signals")
def antifraud_journal(db: Session = Depends(get_db)):
    return mock_center.journal(db)


@app.post("/api/antifraud/simulate-incoming", dependencies=[Depends(check_admin)])
async def simulate_incoming(body: SimulateSignalIn | None = None, db: Session = Depends(get_db)):
    if body and body.account_id:
        a = db.get(Account, body.account_id)
    else:
        a = db.query(Account).filter_by(card_key=f"{SIGNAL_CARD[0].lower()}:{SIGNAL_CARD[1]}").first()
    if not a:
        raise HTTPException(404, "Счёт не найден")
    res = mock_center.receive_signal(db, a)
    scoring.compute(db)
    await hub.broadcast("antifraud_signal", res["signal"])
    await hub.broadcast("graph_updated", {"focus": a.id, "reason": "antifraud_in"})
    for c in res["warned_clients"]:
        await hub.broadcast("client_warning", {
            "client_id": c["id"], "card": f"{a.bank} {a.card_mask}",
            "ru": f"Карта {a.bank} {a.card_mask}, на которую вы переводили деньги, отмечена Антифрод-центром как мошенническая. "
                  "Если вас просят перевести ещё — это обман. Позвоните в банк по номеру на карте.",
            "kk": f"Сіз ақша аударған {a.bank} {a.card_mask} картасы Антифрод-орталығында алаяқтық деп белгіленді. "
                  "Тағы аудару сұралса — бұл алдау."})
    await hub.broadcast("metrics", service.metrics(db))
    return {**res, "account_id": a.id}
