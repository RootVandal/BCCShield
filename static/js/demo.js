// Presenter's panel on the left of the client phone. Each numbered item is a button: one click plays that step
// (in a real bank app these events come from the phone — CallKit / Android — and from the scammer's own actions).
// The steps drive the same functions the app's own buttons call, so the phone shows exactly what a client would see.

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// open the transfer screen, fill a template, send — the presenter skips the confirmation sheet a client would tap
const sendTpl = async (kind) => { closeOverlay(); go("transfer"); await wait(250); tpl(kind); await wait(450); await submitTransfer(); };
// The presenter is whoever holds the key — or anyone on the machine that runs the server: locally the server
// accepts presenter actions without a key, so the panel must not ask for one either.
const isPresenter = () => !!KEYS.admin || ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
const needKey = () => { if (isPresenter()) return false; toast("Нужен ключ ведущего: один раз откройте /analyst?key=…", "danger", 6000); return true; };

// The decoy mode (remote-access app → the scammer is shown «перевод выполнен») is kept in the product but hidden
// from the demo: its steps appear only with ?decoy=1 in the address. Scenario numbers are assigned on render.
const SHOW_DECOY = new URLSearchParams(location.search).has("decoy");
const DEMO = {
  done: new Set(),
  steps: [
    { group: "Сценарий {n} · Звонок и семья" },
    { id: "call", html: '<b>Звонок с незнакомого номера.</b> Телефон сообщает банку о звонке — без микрофона. Жёлтый баннер у Сауле, сыну в Telegram: «подозрительный звонок».',
      run: async () => { closeOverlay(); await phoneCall({ caller: "+7 701 ••• 45 67", caller_kind: "unknown", minutes_ago: 12 }); go("call"); } },
    { id: "loan", html: '<b>Кредит</b> 1 500 000 ₸ «по просьбе банка»: деньги не выданы, заявка ушла Айдару.',
      run: async () => { closeOverlay(); S.loanAmount = 1500000; go("loan"); await wait(300); document.querySelector('[onclick^="takeLoan"]')?.click(); } },
    { id: "transfer", html: '<b>Перевод</b> на «безопасный счёт» Kaspi •• 4417: на паузе. Во вкладке родственника нажмите «Отклонить».',
      run: () => sendTpl("scam") },
    { group: "Сценарий {n} · Приманка", decoy: true },
    { id: "anydesk", decoy: true, html: '<b>«Установите AnyDesk»</b> — экран видит мошенник, поэтому тревоги с экрана исчезают.',
      run: async () => { closeOverlay(); await remoteApp("AnyDesk"); go("home"); } },
    { id: "decoy1", decoy: true, html: 'Мошенник вводит <b>свою карту</b> Kaspi •• 4417: видит «Перевод выполнен», а деньги на месте, номер — в Антифрод-центре.',
      run: () => sendTpl("scam") },
    { id: "decoy2", decoy: true, html: '«Не дошло, вот <b>другая карта</b>» Halyk •• 5521 — ловим и её.',
      run: () => sendTpl("dtp") },
    { id: "reveal", decoy: true, html: '<b>AnyDesk закрыт</b> — Сауле видит правду: «Это была ловушка».',
      run: async () => { closeOverlay(); await remoteApp(null); } },
    { group: "Сценарий {n} · Захват аккаунта (Fraud DNA)" },
    { id: "dna-login", html: '<b>Вход с нового устройства в 03:00</b> — без звонка. Банк сравнивает с «почерком» Сауле: чужое устройство, ночь.',
      run: async () => { closeOverlay(); if (needKey()) throw new Error("Нужен ключ ведущего"); await newSession("win-chrome-9f", "Windows ПК", 3); go("home"); } },
    { id: "dna-transfer", html: '<b>Перевод 850 000 ₸</b> на незнакомую карту: цифровой почерк высокий, перевод на паузе, запрос Айдару — «новое устройство, ночь, сумма в десятки раз выше обычной».',
      run: () => sendTpl("takeover") },
    { group: "Контроль · система не мешает" },
    { id: "ctl-son", html: '<b>Звонит сын</b> — риск 0, никаких предупреждений.',
      run: async () => { closeOverlay(); await phoneCall({ caller: "Айдар (сын)", caller_kind: "contact", minutes_ago: 4 }); go("call"); } },
    { id: "ctl-dna", html: '<b>Перевод сыну 40 000 ₸</b> со знакомого устройства днём — почерк низкий, проходит сразу.',
      run: async () => { if (isPresenter()) await newSession("iphone-saule", "iPhone Сауле", 13); await sendTpl("son"); } },
    { group: "Цифровой профиль · как это видит клиент" },
    { id: "prof-safe", html: '<b>Получатель с хорошим рейтингом</b> — одна спокойная зелёная строка, клиента ничем не беспокоим.',
      run: async () => { closeOverlay(); go("transfer"); tpl("son"); } },
    { id: "prof-danger", html: '<b>Получатель с плохим рейтингом</b> — счёт уже есть в базе банка: карточка профиля, низкий рейтинг и «возможно мошенничество» ещё до перевода.',
      run: async () => { closeOverlay(); go("transfer"); tpl("scam"); } },
    { id: "prof-me", html: '<b>Мой цифровой профиль</b> — с чем банк сравнивает операции Сауле и её собственный рейтинг.',
      run: async () => { closeOverlay(); go("profile"); } },
  ],
};

// Numbers that show the reliability rating at each level. The bank matches a card by bank + last four digits,
// so on stage any twelve digits followed by these four give the same result. Deterministic demo data.
DEMO.tab = localStorage.getItem("bcc.panelTab") || "steps";
DEMO.numbers = [
  { mode: "card", bank: "Kaspi", last4: "4417", cls: "bad", score: "11", note: "карта мошенника из сценария 1 — «Опасно: возможно мошенничество»" },
  { mode: "card", bank: "Freedom", last4: "5512", cls: "bad", score: "19", note: "ещё один дроп — красная карточка" },
  { mode: "card", bank: "Kaspi", last4: "2469", cls: "mid", score: "40", note: "под вопросом — жёлтая карточка «Будьте внимательны»" },
  { mode: "card", bank: "Forte", last4: "5686", cls: "mid", score: "40", note: "под вопросом — жёлтая карточка" },
  { mode: "card", bank: "Halyk", last4: "7367", cls: "good", score: "100", note: "обычная карта другого банка — одна зелёная строка" },
  { mode: "phone", bank: "BCC", phone: "+7 701 555 12 02", cls: "good", score: "100", note: "Айдар, сын — клиент BCC, зелёная строка" },
  { mode: "card", bank: "Halyk", last4: "7788", cls: "new", score: "новый", note: "счёт банку не встречался — «Новый счёт», рейтинга нет" },
];

function fillNumber(i) {
  const n = DEMO.numbers[i];
  closeOverlay(); go("transfer");
  Object.assign(S.form, { mode: n.mode, bank: n.bank, card: n.mode === "card" ? `•••• •••• •••• ${n.last4}` : "", phone: n.phone || "", amount: "", pasted: false, openedAt: Date.now() });
  render(); checkRecipient();
}

function togglePanel(open) {
  const on = open ?? !document.body.classList.contains("panel-open");
  document.body.classList.toggle("panel-open", on);
  document.getElementById("panel-handle")?.setAttribute("aria-expanded", String(on));
  localStorage.setItem("bcc.panel", on ? "open" : "closed");
}
function setPanelTab(tab) { DEMO.tab = tab; localStorage.setItem("bcc.panelTab", tab); renderDemo(); }

function renderDemo() {
  const el = document.getElementById("demo-panel");
  if (!el) return;
  let n = 0;
  const steps = `<ol>${DEMO.steps.filter((s) => SHOW_DECOY || !s.decoy).map((s) => s.group ? `<li class="group">${s.group.replace("{n}", () => ++n)}</li>`
      : `<li class="step ${DEMO.done.has(s.id) ? "done" : ""}" role="button" tabindex="0" onclick="runDemo('${s.id}', this)" onkeydown="event.key==='Enter'&&runDemo('${s.id}', this)">${s.html}</li>`).join("")}</ol>
    <p class="mt-5 text-[12px] faint">Один клик — один шаг. На сайте шаги сценария «Захват аккаунта» требуют ключа ведущего.</p>`;
  const numbers = `<p class="mb-3">Чтобы показать, что рейтинг работает: выберите банк и введите номер карты. Банк узнаёт счёт по <b>банку и последним четырём цифрам</b>, первые двенадцать — любые. Нажатие на строку заполняет форму само.</p>
    ${DEMO.numbers.map((n, i) => `<button type="button" class="num-row" onclick="fillNumber(${i})">
      <span class="min-w-0"><span class="n-main block">${n.mode === "card" ? `${n.bank} · …${n.last4}` : `${n.bank} · ${n.phone}`}</span><span class="n-sub block">${n.note}</span></span>
      <span class="n-score ${n.cls}">${n.score}</span></button>`).join("")}
    <p class="mt-4 text-[12px] faint">Число справа — рейтинг надёжности из 100 на чистом демо; после сценариев он может стать ниже. Свой рейтинг Сауле — аватар на главной.</p>`;
  el.innerHTML = `
    <div class="side-head"><img src="/static/brand/logo.svg" alt="" width="24" height="24"><span class="text-[13px]">BCC Shield (демо) · пульт ведущего</span>
      <button class="side-close" type="button" onclick="togglePanel(false)" aria-label="Скрыть пульт"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
    <div class="side-tabs" role="tablist"><button type="button" role="tab" class="${DEMO.tab === "steps" ? "on" : ""}" onclick="setPanelTab('steps')">Сценарии</button>
      <button type="button" role="tab" class="${DEMO.tab === "numbers" ? "on" : ""}" onclick="setPanelTab('numbers')">Номера для рейтинга</button></div>
    ${DEMO.tab === "numbers" ? numbers : steps}
    <p class="mt-4 text-[12px]"><a class="link" href="/relative" target="_blank">Родственник</a> &nbsp; <a class="link" href="/analyst" target="_blank">Аналитик</a> &nbsp; <a class="link" href="/client?mode=phone" target="_blank">Режим телефона</a> &nbsp; <button class="link" onclick="resetDemo()">Начать заново</button></p>`;
}

// S opens and closes the panel, Esc closes it (not while typing in a field)
document.addEventListener("keydown", (e) => {
  if (e.target.closest("input, textarea, select") || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.code === "KeyS") togglePanel();
  else if (e.key === "Escape") togglePanel(false);
});
if (localStorage.getItem("bcc.panel") === "open") togglePanel(true);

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
  if (!isPresenter()) return toast("Сброс доступен ведущему: на главной странице демо нажмите «Аналитик антифрода» — ссылка с ключом запомнит вас как ведущего.", "danger", 7000);
  try { await api("/api/demo/reset", { body: {} }); } catch (e) { toast(esc(e.message), "danger"); }
}

renderDemo();
