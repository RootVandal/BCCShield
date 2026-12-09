// Presenter's panel on the left of the client phone. Each numbered item is a button: one click plays that step
// (in a real bank app these events come from the phone — CallKit / Android — and from the scammer's own actions).
// The steps drive the same functions the app's own buttons call, so the phone shows exactly what a client would see.

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// open the transfer screen, fill a template, send — the presenter skips the confirmation sheet a client would tap
const sendTpl = async (kind) => { closeOverlay(); go("transfer"); await wait(250); tpl(kind); await wait(450); await submitTransfer(); };
const needKey = () => { if (KEYS.admin) return false; toast("Нужен ключ ведущего: один раз откройте /analyst?key=…", "danger", 6000); return true; };

const DEMO = {
  done: new Set(),
  steps: [
    { group: "Сценарий 1 · Звонок и семья" },
    { id: "call", html: '<b>Звонок с незнакомого номера.</b> Телефон сообщает банку о звонке — без микрофона. Жёлтый баннер у Сауле, сыну в Telegram: «подозрительный звонок».',
      run: async () => { closeOverlay(); await phoneCall({ caller: "+7 701 ••• 45 67", caller_kind: "unknown", minutes_ago: 12 }); go("call"); } },
    { id: "loan", html: '<b>Кредит</b> 1 500 000 ₸ «по просьбе банка»: деньги не выданы, заявка ушла Айдару.',
      run: async () => { closeOverlay(); S.loanAmount = 1500000; go("loan"); await wait(300); document.querySelector('[onclick^="takeLoan"]')?.click(); } },
    { id: "transfer", html: '<b>Перевод</b> на «безопасный счёт» Kaspi •• 4417: на паузе. Во вкладке родственника нажмите «Отклонить».',
      run: () => sendTpl("scam") },
    { group: "Сценарий 2 · Приманка" },
    { id: "anydesk", html: '<b>«Установите AnyDesk»</b> — экран видит мошенник, поэтому тревоги с экрана исчезают.',
      run: async () => { closeOverlay(); await remoteApp("AnyDesk"); go("home"); } },
    { id: "decoy1", html: 'Мошенник вводит <b>свою карту</b> Kaspi •• 4417: видит «Перевод выполнен», а деньги на месте, номер — в Антифрод-центре.',
      run: () => sendTpl("scam") },
    { id: "decoy2", html: '«Не дошло, вот <b>другая карта</b>» Halyk •• 5521 — ловим и её.',
      run: () => sendTpl("dtp") },
    { id: "reveal", html: '<b>AnyDesk закрыт</b> — Сауле видит правду: «Это была ловушка».',
      run: async () => { closeOverlay(); await remoteApp(null); } },
    { group: "Сценарий 3 · Захват аккаунта (Fraud DNA)" },
    { id: "dna-login", html: '<b>Вход с нового устройства в 03:00</b> — без звонка. Банк сравнивает с «почерком» Сауле: чужое устройство, ночь.',
      run: async () => { closeOverlay(); if (needKey()) throw new Error("Нужен ключ ведущего"); await newSession("win-chrome-9f", "Windows ПК", 3); go("home"); } },
    { id: "dna-transfer", html: '<b>Перевод 850 000 ₸</b> на незнакомую карту: цифровой почерк высокий, перевод на паузе, запрос Айдару — «новое устройство, ночь, сумма в десятки раз выше обычной».',
      run: () => sendTpl("takeover") },
    { group: "Контроль · система не мешает" },
    { id: "ctl-son", html: '<b>Звонит сын</b> — риск 0, никаких предупреждений.',
      run: async () => { closeOverlay(); await phoneCall({ caller: "Айдар (сын)", caller_kind: "contact", minutes_ago: 4 }); go("call"); } },
    { id: "ctl-dna", html: '<b>Перевод сыну 40 000 ₸</b> со знакомого устройства днём — почерк низкий, проходит сразу.',
      run: async () => { if (KEYS.admin) await newSession("iphone-saule", "iPhone Сауле", 13); await sendTpl("son"); } },
    { group: "Цифровой профиль · как это видит клиент" },
    { id: "prof-safe", html: '<b>Получатель с хорошим рейтингом</b> — одна спокойная зелёная строка, клиента ничем не беспокоим.',
      run: async () => { closeOverlay(); go("transfer"); tpl("son"); } },
    { id: "prof-danger", html: '<b>Получатель с плохим рейтингом</b> — счёт уже есть в базе банка: карточка профиля, низкий рейтинг и «возможно мошенничество» ещё до перевода.',
      run: async () => { closeOverlay(); go("transfer"); tpl("scam"); } },
    { id: "prof-me", html: '<b>Мой цифровой профиль</b> — с чем банк сравнивает операции Сауле и её собственный рейтинг.',
      run: async () => { closeOverlay(); go("profile"); } },
  ],
};

function renderDemo() {
  const el = document.getElementById("demo-panel");
  if (!el) return;
  el.innerHTML = `
    <div class="flex items-center gap-2 mb-5"><img src="/static/brand/logo.svg" alt="" width="26" height="26"><span class="text-[13px] text-[color:var(--text)]">BCC Shield (демо) · пульт ведущего</span></div>
    <ol>${DEMO.steps.map((s) => s.group ? `<li class="group">${s.group}</li>`
      : `<li class="step ${DEMO.done.has(s.id) ? "done" : ""}" role="button" tabindex="0" onclick="runDemo('${s.id}', this)" onkeydown="event.key==='Enter'&&runDemo('${s.id}', this)">${s.html}</li>`).join("")}</ol>
    <p class="mt-5 text-[12px] faint">Один клик — один шаг. Шаги сценария 3 требуют ключа ведущего.</p>
    <p class="mt-3 text-[12px]"><a class="link" href="/relative" target="_blank">Родственник</a> &nbsp; <a class="link" href="/analyst" target="_blank">Аналитик</a> &nbsp; <a class="link" href="/client?mode=phone" target="_blank">Режим телефона</a> &nbsp; <span class="link" role="button" tabindex="0" onclick="resetDemo(this)">Начать заново</span></p>`;
}

async function runDemo(id, li) {
  if (li.dataset.busy) return;
  li.dataset.busy = "1";
  try {
    await DEMO.steps.find((s) => s.id === id).run();
    DEMO.done.add(id);
  } catch (e) { if (e.message !== "Нужен ключ ведущего") toast(esc(e.message || "Не получилось"), "danger"); }
  renderDemo();
}

async function resetDemo() {
  if (!KEYS.admin) return toast("Сброс доступен ведущему: откройте один раз панель аналитика по ссылке с ключом.", "danger", 6000);
  try { await api("/api/demo/reset", { body: {} }); } catch (e) { toast(esc(e.message), "danger"); }
}

renderDemo();
