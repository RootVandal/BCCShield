// Client mobile app (Сауле), BCC-style demo. Single-page: screens + overlays, live via WebSocket.
const T = {
  ru: {
    hello: "Здравствуйте", balance: "Баланс", frozen: "заморожено до решения", transfer: "Перевод", loan: "Кредит",
    callGuard: "Защита звонка", shield: "Семейный щит", history: "История", all: "Все", back: "Назад",
    protectionOn: "Режим защиты включён: переводы — только с подтверждением", byCard: "По карте", byPhone: "По телефону",
    bank: "Банк получателя", card: "Номер карты", phone: "Телефон", amount: "Сумма", send: "Перевести",
    templates: "Шаблоны для демо", shieldOnNote: "Семейный щит включён", loanTitle: "Быстрый кредит",
    loanNote: "Одобрение за 1 минуту, деньги сразу на карте (демо)", getLoan: "Получить",
    callIdle: "Включите защиту, когда говорите по телефону на громкой связи. Приложение слушает собеседника и предупредит, если это мошенники.",
    startCall: "Включить защиту звонка", endCall: "Завершить звонок", risk: "Риск мошенничества",
    manual: "Фраза собеседника", sendPhrase: "Отправить", mic: "Микрофон", micOn: "Слушаю…", scenarios: "Готовые сценарии",
    feedEmpty: "Реплики собеседника появятся здесь", privacy: "Текст звонка не сохраняется — только оценка риска и сработавшие фразы.",
    mediumTitle: "Похоже на мошенников",
    mediumText: "Банк никогда не просит переводить деньги на «безопасный счёт» и не спрашивает коды.",
    hangup: "Положить трубку", imSafe: "Я в безопасности",
    highTitle: "СТОП. Вам звонят мошенники",
    highL1: "Банк никогда не просит переводить деньги на «безопасный счёт».",
    highL2: "Никому не называйте коды из СМС и не берите кредит по просьбе звонящего.",
    highL3: "Мы включили режим защиты: переводы — только с подтверждением", scheme: "Схема",
    checkBank: "Проверить: звонит ли мне банк?", close: "Закрыть",
    qTitle: "Пара вопросов перед переводом", qText: "Мошенники часто звонят от имени банка. Ответьте честно — это защитит ваши деньги.",
    q1: "Вам сейчас звонят?", q2: "Вас просят перевести деньги на «безопасный счёт»?", q3: "Звонящий представился сотрудником банка или полиции?",
    yes: "Да", no: "Нет", continue: "Продолжить", cancel: "Отменить",
    pausedTitle: "Перевод приостановлен для вашей безопасности", pausedSent: "Мы отправили запрос",
    pausedCooling: "Если ответа не будет, перевод выполнится через", whyPaused: "Почему",
    opPausedTitle: "Операция приостановлена для вашей безопасности", opPausedCooling: "Если ответа не будет, операция выполнится через",
    rejectedTitle: "Перевод отменён", rejectedText: "Ваши деньги в безопасности. Получатель передан в Антифрод-центр.",
    doneTitle: "Перевод выполнен", toHome: "На главную", blockedTitle: "Перевод заблокирован",
    blockedText: "Счёт получателя заморожен банком как мошеннический. Деньги не списаны.",
    loanDone: "Кредит зачислен", settings: "Настройки щита", trusted: "Доверенное лицо", threshold: "Порог суммы",
    tgLink: "Подключить Telegram родственника", shieldToggle: "Семейный щит", shieldOffNote: "Отключение — только с подтверждением доверенного лица или через 24 часа.",
    protection: "Режим защиты", on: "включён", off: "выключен", language: "Язык",
    loanWarn: "Если по телефону вас просят оформить кредит — это мошенники. Банк так не делает.",
    family: "Семейный щит", trustedList: "Доверенные лица", addTrusted: "Добавить доверенное лицо",
    familyEmpty: "Добавьте близкого человека. Он будет видеть ваши переводы и подтверждать крупные и подозрительные.",
    loanSent: "Заявка отправлена на подтверждение",
    cash: "Наличные", cashTitle: "Снять наличные", cashNote: "Получение в кассе отделения или в банкомате (демо)", cashGo: "Снять",
    cashWarn: "Если по телефону просят снять деньги и передать курьеру, «на хранение» или купить валюту — это мошенники.",
    deposit: "Депозит", depositTitle: "Депозит «Сенім»", depositNote: "14,5% годовых · до декабря 2027",
    depositClose: "Закрыть досрочно", depositLoss: "При досрочном закрытии начисленные проценты пропадут. Деньги придут на карту.",
    depositWarn: "Мошенники просят «перевести накопления в безопасное место». Банк так никогда не делает.",
    depositEmpty: "Депозит закрыт",
    cashDone: "Наличные выданы", depositDone: "Депозит закрыт", depositDoneText: "Деньги зачислены на карту",
    opRejected: "Операция отменена", opRejectedText: "Доверенное лицо остановило операцию. Ваши деньги на месте.",
    loanCooling: "Кредит заморожен", loanCoolingText: "Сейчас идёт подозрительный звонок. Деньги поступят через 5 минут, если не отмените.",
    telecom: "Оператор связи: вам звонят с номера из базы мошенников. Не переводите и не снимайте деньги.",
    q2cash: "Вас просят снять деньги и передать курьеру, «на хранение» или купить валюту?",
    callTile: "Звонок", phoneTitle: "Звонок на телефоне", phoneNone: "Сейчас звонка нет",
    phoneHow: "Это видит любое приложение через iOS CallKit и Android: факт звонка, длительность и есть ли номер в контактах. Без микрофона и записи разговора.",
    ctxRisk: "Риск по контексту", demoPhone: "Демо: что сообщает телефон", demoUnknown: "Незнакомый номер · идёт 12 мин",
    demoHidden: "Скрытый номер · 3 мин", demoSon: "Звонит сын", demoRemote: "Открыт AnyDesk", demoHang: "Положить трубку",
    speakerTitle: "Проверить разговор на громкой связи", speakerNote: "По желанию клиента: включите громкую связь, и TrustLink разберёт фразы звонящего. Это дополнительный сигнал, щит работает и без него.",
    speakerStart: "Проверить разговор", phoneMediumTitle: "Осторожно: подозрительный звонок",
    phoneMediumText: "Если звонящий просит перевести деньги, взять кредит, назвать код или установить приложение — это мошенники. Банк так не делает.",
    phoneHighTitle: "СТОП. Похоже, вам звонят мошенники", min: "мин", unknownNum: "Неизвестный номер", hiddenNum: "Скрытый номер",
  },
  kk: {
    hello: "Сәлеметсіз бе", balance: "Теңгерім", frozen: "шешімге дейін тоқтатылған", transfer: "Аударым", loan: "Несие",
    callGuard: "Қоңырауды қорғау", shield: "Отбасы қалқаны", history: "Тарих", all: "Барлығы", back: "Артқа",
    protectionOn: "Қорғау режимі қосулы: аударымдар тек растаумен", byCard: "Карта бойынша", byPhone: "Телефон бойынша",
    bank: "Алушының банкі", card: "Карта нөмірі", phone: "Телефон", amount: "Сома", send: "Аудару",
    templates: "Демо үлгілері", shieldOnNote: "Отбасылық қалқан қосулы", loanTitle: "Жылдам несие",
    loanNote: "1 минутта мақұлдау, ақша бірден картада (демо)", getLoan: "Алу",
    callIdle: "Телефонмен қатты дауыста сөйлескенде қорғауды қосыңыз. Қосымша әңгімелесушіні тыңдап, алаяқтар болса ескертеді.",
    startCall: "Қоңырауды қорғауды қосу", endCall: "Қоңырауды аяқтау", risk: "Алаяқтық қаупі",
    manual: "Әңгімелесушінің сөзі", sendPhrase: "Жіберу", mic: "Микрофон", micOn: "Тыңдап тұрмын…", scenarios: "Дайын сценарийлер",
    feedEmpty: "Әңгімелесушінің сөздері осында шығады", privacy: "Қоңырау мәтіні сақталмайды — тек қауіп бағасы мен табылған сөздер.",
    mediumTitle: "Алаяқтарға ұқсайды",
    mediumText: "Банк ешқашан ақшаны «қауіпсіз шотқа» аударуды сұрамайды және кодтарды сұрамайды.",
    hangup: "Тұтқаны қою", imSafe: "Мен қауіпсіздікте",
    highTitle: "ТОҚТАҢЫЗ. Сізге алаяқтар қоңырау шалып тұр",
    highL1: "Банк ешқашан ақшаны «қауіпсіз шотқа» аударуды сұрамайды.",
    highL2: "СМС кодтарын ешкімге айтпаңыз және қоңырау шалушының өтінішімен несие алмаңыз.",
    highL3: "Біз қорғау режимін қостық: аударымдар тек растаумен —", scheme: "Схема",
    checkBank: "Тексеру: банк маған қоңырау шалып тұр ма?", close: "Жабу",
    qTitle: "Аударым алдында бірнеше сұрақ", qText: "Алаяқтар жиі банк атынан қоңырау шалады. Шынын айтыңыз — бұл ақшаңызды қорғайды.",
    q1: "Сізге қазір қоңырау шалып тұр ма?", q2: "Сізден ақшаны «қауіпсіз шотқа» аударуды сұрай ма?", q3: "Қоңырау шалушы банк немесе полиция қызметкері ретінде танысты ма?",
    yes: "Иә", no: "Жоқ", continue: "Жалғастыру", cancel: "Бас тарту",
    pausedTitle: "Аударым сіздің қауіпсіздігіңіз үшін тоқтатылды", pausedSent: "Біз сұраныс жібердік:",
    pausedCooling: "Жауап болмаса, аударым мына уақыттан кейін орындалады", whyPaused: "Себебі",
    opPausedTitle: "Операция сіздің қауіпсіздігіңіз үшін тоқтатылды", opPausedCooling: "Жауап болмаса, операция мына уақыттан кейін орындалады",
    rejectedTitle: "Аударым тоқтатылды", rejectedText: "Ақшаңыз қауіпсіз. Алушы Антифрод-орталығына жіберілді.",
    doneTitle: "Аударым орындалды", toHome: "Басты бетке", blockedTitle: "Аударым бұғатталды",
    blockedText: "Алушының шотын банк алаяқтық ретінде бұғаттады. Ақша есептен шығарылмады.",
    loanDone: "Несие есептелді", settings: "Қалқан баптаулары", trusted: "Сенімді адам", threshold: "Сома шегі",
    tgLink: "Туысқанның Telegram-ын қосу", shieldToggle: "Отбасылық қалқан", shieldOffNote: "Өшіру — тек сенімді адамның растауымен немесе 24 сағаттан кейін.",
    protection: "Қорғау режимі", on: "қосулы", off: "өшірулі", language: "Тіл",
    loanWarn: "Телефон арқылы несие рәсімдеуді сұраса — бұл алаяқтар. Банк олай істемейді.",
    family: "Отбасы қалқаны", trustedList: "Сенімді адамдар", addTrusted: "Сенімді адам қосу",
    familyEmpty: "Жақын адамыңызды қосыңыз. Ол аударымдарыңызды көріп, ірі және күдікті аударымдарды растайды.",
    loanSent: "Өтінім растауға жіберілді",
    cash: "Қолма-қол", cashTitle: "Қолма-қол ақша алу", cashNote: "Бөлімшенің кассасында немесе банкоматта (демо)", cashGo: "Алу",
    cashWarn: "Телефонмен ақшаны шешіп, курьерге беруді, «сақтауға» беруді немесе валюта сатып алуды сұраса — бұл алаяқтар.",
    deposit: "Депозит", depositTitle: "«Сенім» депозиті", depositNote: "Жылдық 14,5% · 2027 жылдың желтоқсанына дейін",
    depositClose: "Мерзімінен бұрын жабу", depositLoss: "Мерзімінен бұрын жапқанда пайыздар жойылады. Ақша картаға түседі.",
    depositWarn: "Алаяқтар «жинақты қауіпсіз жерге аударуды» сұрайды. Банк ешқашан олай істемейді.",
    depositEmpty: "Депозит жабылды",
    cashDone: "Ақша берілді", depositDone: "Депозит жабылды", depositDoneText: "Ақша картаға түсті",
    opRejected: "Операция тоқтатылды", opRejectedText: "Сенімді адам операцияны тоқтатты. Ақшаңыз орнында.",
    loanCooling: "Несие тоқтатылды", loanCoolingText: "Қазір күдікті қоңырау жүріп жатыр. Ақша 5 минуттан кейін түседі, егер бас тартпасаңыз.",
    telecom: "Байланыс операторы: сізге алаяқтар базасындағы нөмірден қоңырау шалуда. Ақша аудармаңыз және шешпеңіз.",
    q2cash: "Сізден ақшаны шешіп, курьерге, «сақтауға» беруді немесе валюта сатып алуды сұрай ма?",
    callTile: "Қоңырау", phoneTitle: "Телефондағы қоңырау", phoneNone: "Қазір қоңырау жоқ",
    phoneHow: "Мұны кез келген қосымша iOS CallKit және Android арқылы көреді: қоңырау фактісі, ұзақтығы және нөмір контактілерде бар ма. Микрофонсыз және жазбасыз.",
    ctxRisk: "Контекст бойынша қауіп", demoPhone: "Демо: телефон не хабарлайды", demoUnknown: "Бейтаныс нөмір · 12 мин",
    demoHidden: "Жасырын нөмір · 3 мин", demoSon: "Ұлы қоңырау шалуда", demoRemote: "AnyDesk ашық", demoHang: "Тұтқаны қою",
    speakerTitle: "Қатты дауыстағы әңгімені тексеру", speakerNote: "Клиенттің қалауы бойынша: қатты дауысты қосыңыз, TrustLink қоңырау шалушының сөздерін талдайды. Бұл қосымша сигнал, қалқан онсыз да жұмыс істейді.",
    speakerStart: "Әңгімені тексеру", phoneMediumTitle: "Абайлаңыз: күдікті қоңырау",
    phoneMediumText: "Қоңырау шалушы ақша аударуды, несие алуды, кодты айтуды немесе қосымша орнатуды сұраса — бұл алаяқтар. Банк олай істемейді.",
    phoneHighTitle: "ТОҚТА. Сізге алаяқтар қоңырау шалып жатқан сияқты", min: "мин", unknownNum: "Белгісіз нөмір", hiddenNum: "Жасырын нөмір",
  },
};

// ---- dictionary additions: the new screens, and words that used to be Russian-only -----------------
Object.assign(T.ru, {
  tabHome: "Главная", tabTransfers: "Переводы", tabShield: "Щит", demoTag: "Демо · не продукт АО «Банк ЦентрКредит»",
  shieldActive: "Защита активна", shieldInactive: "Щит выключен", recipient: "Получатель", operation: "Операция",
  confirmTitle: "Проверьте перевод", enterAmount: "Введите сумму", next: "Продолжить", term: "Срок", months: "мес.",
  payment: "Платёж в месяц", incoming: "входящий", outgoing: "исходящий", feedTitle: "Лента разговора",
  normalCall: "Обычный звонок", notLikeYou: "Операция не похожа на вас", cardBcc: "Карта BCC", mediumRisk: "средний риск",
  rating: "рейтинг", ratingFull: "Рейтинг надёжности", recipProfile: "Цифровой профиль получателя",
  recipDanger: "Опасно: возможно мошенничество",
  recipAdvice: "Не переводите, если вас торопят или просят об этом по телефону. Банк никогда не просит переводить деньги на «безопасный счёт».",
  myProfile: "Мой цифровой профиль", profileIntro: "Банк знает, как вы обычно пользуетесь приложением, и сравнивает с этим каждую операцию. Обычные платежи проходят без вопросов. Если операция не похожа на вас — мы приостановим её и спросим близкого человека.",
  profileRating: "Ваш рейтинг надёжности", profileRatingNote: "Его видят те, кто переводит вам деньги: только число и уровень, без ваших операций.",
  pUsual: "Как вы обычно пользуетесь", pAmount: "Обычный перевод", pUpTo: "редко больше", pTime: "Обычное время", pDevices: "Ваши устройства",
  pRecipients: "Частые получатели", pOps: "Операций в истории", pNow: "Сейчас", pDeviceKnown: "устройство знакомо", pDeviceNew: "новое устройство",
  pFew: "Пока мало истории: профиль появится после нескольких операций.", pTimes: "раз",
  pPrivacy: "Профиль строится только из ваших собственных операций. Пол, национальность, язык и регион не учитываются.",
});
Object.assign(T.kk, {
  tabHome: "Басты", tabTransfers: "Аударымдар", tabShield: "Қалқан", demoTag: "Демо · «Банк ЦентрКредит» АҚ өнімі емес",
  shieldActive: "Қорғау қосулы", shieldInactive: "Қалқан өшірулі", recipient: "Алушы", operation: "Операция",
  confirmTitle: "Аударымды тексеріңіз", enterAmount: "Соманы енгізіңіз", next: "Жалғастыру", term: "Мерзімі", months: "ай",
  payment: "Айлық төлем", incoming: "кіріс", outgoing: "шығыс", feedTitle: "Әңгіме таспасы",
  normalCall: "Әдеттегі қоңырау", notLikeYou: "Операция сізге ұқсамайды", cardBcc: "BCC картасы", mediumRisk: "орташа қауіп",
  rating: "рейтинг", ratingFull: "Сенімділік рейтингі", recipProfile: "Алушының цифрлық профилі",
  recipDanger: "Қауіпті: алаяқтық болуы мүмкін",
  recipAdvice: "Сізді асықтырса немесе телефон арқылы сұраса, аудармаңыз. Банк ешқашан ақшаны «қауіпсіз шотқа» аударуды сұрамайды.",
  myProfile: "Менің цифрлық профилім", profileIntro: "Банк сіздің қосымшаны әдетте қалай қолданатыныңызды біледі және әр операцияны соған салыстырады. Әдеттегі төлемдер сұрақсыз өтеді. Операция сізге ұқсамаса — біз оны тоқтатып, жақын адамыңыздан сұраймыз.",
  profileRating: "Сіздің сенімділік рейтингіңіз", profileRatingNote: "Оны сізге ақша аударатындар көреді: тек сан мен деңгей, операцияларыңыз көрсетілмейді.",
  pUsual: "Әдетте қалай қолданасыз", pAmount: "Әдеттегі аударым", pUpTo: "сирек асады", pTime: "Әдеттегі уақыт", pDevices: "Сіздің құрылғыларыңыз",
  pRecipients: "Жиі алушылар", pOps: "Тарихтағы операциялар", pNow: "Қазір", pDeviceKnown: "құрылғы таныс", pDeviceNew: "жаңа құрылғы",
  pFew: "Әзірге тарих аз: профиль бірнеше операциядан кейін пайда болады.", pTimes: "рет",
  pPrivacy: "Профиль тек сіздің өз операцияларыңыздан құрылады. Жыныс, ұлт, тіл және аймақ есепке алынбайды.",
});

const S = {
  client: null, cfg: {}, lang: "ru", screen: "home", transfers: [], scenarios: [],
  call: null,              // {id, risk, level, history:[], feed:[], categories:{}, scheme}
  dismissed: {},           // per-call dismissed alert levels
  pending: null,           // transfer currently shown in paused overlay
  form: { mode: "card", bank: "Kaspi", card: "", phone: "", amount: "", pasted: false, openedAt: Date.now() },
  mic: { on: false, rec: null, stream: null },
  navTrail: ["home"],          // Fraud DNA: the screens visited before the operation
  recipCheck: null,            // Fraud DNA rating of the recipient being entered
};
// /client?mode=phone — the app alone on a real phone: no frame, no presenter panel.
const PHONE_MODE = new URLSearchParams(location.search).get("mode") === "phone";
// Theme: light by default (the look of the bank's app), dark on request. `?theme=dark|light` sets it from the link;
// the choice is kept in localStorage.
const THEME_Q = new URLSearchParams(location.search).get("theme");
if (THEME_Q === "dark" || THEME_Q === "light") localStorage.setItem("bcc.theme", THEME_Q);
function applyTheme() {
  const dark = localStorage.getItem("bcc.theme") === "dark";
  document.getElementById("phone")?.classList.toggle("dark", dark);
  document.body.classList.toggle("theme-dark", dark);
  return dark;
}
function setTheme(theme) { localStorage.setItem("bcc.theme", theme); applyTheme(); render(); }
const isDark = () => localStorage.getItem("bcc.theme") === "dark";
const themeBtn = () => `<button class="icon-btn theme-btn" onclick="setTheme('${isDark() ? "light" : "dark"}')" aria-label="${L("Тема оформления", "Безендіру тақырыбы")}" title="${isDark() ? L("Светлая тема", "Жарық тақырып") : L("Тёмная тема", "Қараңғы тақырып")}">${ic(isDark() ? "sun" : "moon", 19)}</button>`;
const themeToggle = () => `<div class="seg" role="group" aria-label="${L("Тема оформления", "Безендіру тақырыбы")}"><button class="${isDark() ? "" : "on"}" onclick="setTheme('light')">${L("Светлая", "Жарық")}</button><button class="${isDark() ? "on" : ""}" onclick="setTheme('dark')">${L("Тёмная", "Қараңғы")}</button></div>`;
applyTheme();
if (PHONE_MODE) document.body.classList.add("mode-phone");

// Recipient safety rating shown while entering a transfer (Fraud DNA «Денежный след» of the destination).
const RECIP_LABEL = {
  ru: { safe: "Получатель проверен", caution: "Будьте внимательны", danger: "Высокий риск получателя", unknown: "Новый счёт" },
  kk: { safe: "Алушы тексерілген", caution: "Абай болыңыз", danger: "Алушының қаупі жоғары", unknown: "Жаңа шот" },
};
const RECIP_KIND = { safe: ["ok", "shieldCheck"], caution: ["warn", "alert"], danger: ["danger", "alert"], unknown: ["neutral", "info"] };
// The device the app runs on (iOS/Android fingerprint in production). In this demo it is the client's known
// phone; the presenter can stage a login from another device with POST /api/clients/{id}/session.
const deviceId = () => S.client?.device_id || "iphone-saule";
const t = (k) => T[S.lang][k] ?? T.ru[k] ?? k;
const L = (ru, kk) => (S.lang === "kk" ? kk : ru);
const reasonText = (r) => (S.lang === "kk" ? r.kk : r.ru) || r.ru;
const initials = (name) => (name || "?").split(" ").filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
const activeContacts = () => (S.client?.contacts || []).filter((c) => c.status === "active");
const REL_KK = { "сын": "ұлы", "дочь": "қызы", "внук": "немересі", "внучка": "немере қызы", "брат": "бауыры", "сестра": "әпке-сіңлісі",
  "муж": "күйеуі", "жена": "әйелі", "друг": "досы", "другое": "басқа" };
const relLabel = (r) => L(r, REL_KK[r] || r);
const contactNames = () => activeContacts().map((c) => `${c.name} (${relLabel(c.relation)})`).join(", ");
// «запрос Айдару (сын)» — RU dative for the name; KZ keeps the nominative (its dative needs vowel harmony)
const contactNamesCase = () => S.lang === "ru"
  ? activeContacts().map((c) => `${dativeName(c.name)} (${relLabel(c.relation)})`).join(", ")
  : contactNames();
const maskCard = (v) => { const d = String(v || "").replace(/\D/g, ""); return d.length >= 4 ? `•• ${d.slice(-4)}` : v; };

// Own icon set (24px grid, stroke) — nothing is taken from any bank's app.
const svg = (d, attrs = 'fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"') => `<svg viewBox="0 0 24 24" ${attrs}>${d}</svg>`;
const SHIELD_PATH = '<path d="M12 3 5 5.7v5.7c0 4.3 2.9 8 7 9.6 4.1-1.6 7-5.3 7-9.6V5.7L12 3Z"/>';
const ICONS = {
  home: svg('<path d="M4 11.2 12 4l8 7.2V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1v-7.8Z"/>'),
  transfer: svg('<path d="M7 8h12l-3-3M17 16H5l3 3"/>'),
  history: svg('<rect x="5" y="3.5" width="14" height="17" rx="2.5"/><path d="M9 8.5h6M9 12h6M9 15.5h3.5"/>'),
  shield: svg(SHIELD_PATH),
  shieldCheck: svg(SHIELD_PATH + '<path d="m9 12 2.1 2.1L15 10"/>'),
  loan: svg('<rect x="3" y="6" width="18" height="12" rx="2.5"/><circle cx="12" cy="12" r="2.5"/>'),
  call: svg('<path d="M5 4h3l2 5-2 1a11 11 0 0 0 6 6l1-2 5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>'),
  cash: svg('<path d="M4 8h16v9H4z"/><path d="M8 8V6h8v2M12 11v3M10.5 12.5h3"/>'),
  deposit: svg('<path d="M3 10 12 4l9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>'),
  back: svg('<path d="m15 18-6-6 6-6"/>'),
  chevron: svg('<path d="m9 6 6 6-6 6"/>'),
  mic: svg('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>'),
  play: svg('<path d="M7 4v16l13-8z"/>', 'fill="currentColor"'),
  alert: svg('<path d="M12 8.5v5M12 16.6v.4"/><path d="M10.3 3.9 2.6 17.3A2 2 0 0 0 4.3 20h15.4a2 2 0 0 0 1.7-2.7L13.7 3.9a2 2 0 0 0-3.4 0Z"/>'),
  check: svg('<path d="m5 12.5 4.5 4.5L19 7.5"/>'),
  cross: svg('<path d="M6 6l12 12M18 6 6 18"/>'),
  hourglass: svg('<path d="M6 3h12M6 21h12M7 3c0 5 5 6 5 9s-5 4-5 9M17 3c0 5-5 6-5 9s5 4 5 9"/>'),
  signal: svg('<path d="M12 21v-9"/><circle cx="12" cy="9.5" r="2"/><path d="M8 13.5a5.6 5.6 0 0 1 0-8M16 5.5a5.6 5.6 0 0 1 0 8M5 16.5a9.8 9.8 0 0 1 0-14M19 2.5a9.8 9.8 0 0 1 0 14"/>'),
  info: svg('<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.6v.4"/>'),
  plus: svg('<path d="M12 5v14M5 12h14"/>'),
  moon: svg('<path d="M20 14.5A8 8 0 0 1 9.5 4a7 7 0 1 0 10.5 10.5z"/>'),
  sun: svg('<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/>'),
  user: svg('<circle cx="12" cy="8.5" r="3.6"/><path d="M5 20c.6-3.6 3.4-5.6 7-5.6s6.4 2 7 5.6"/>'),
};
const ic = (name, size = 20) => ICONS[name].replace("<svg", `<svg width="${size}" height="${size}"`);

// ---------- rendering --------------------------------------------------------------------------------
function header(title, back = "home") {
  return `<div class="topbar"><button class="icon-btn" onclick="go('${back}')" aria-label="${t("back")}">${ic("back", 22)}</button><h2>${title}</h2></div>`;
}

function langToggle() {
  return `<div class="seg" role="group" aria-label="${t("language")}"><button class="${S.lang === "ru" ? "on" : ""}" onclick="setLang('ru')">RU</button><button class="${S.lang === "kk" ? "on" : ""}" onclick="setLang('kk')">KZ</button></div>`;
}

function note(kind, html, icon = "alert", attrs = "") {
  return `<div class="note ${kind}" ${attrs}><span class="note-ic">${ic(icon, 18)}</span><div>${html}</div></div>`;
}

const STATUS_KK = { completed: "Орындалды", pending_relative: "Туысты күтуде", cooling: "Суыту", rejected: "Қабылданбады",
  blocked: "Бұғатталды", decoy: "Жем: ақша орнында", decoy_done: "Жем: кеткен жоқ" };
const stPill = (s) => `<span class="pill ${s}">${L(STATUS_RU[s] || s, STATUS_KK[s] || s)}</span>`;

function txRow(tx) {
  const dep = tx.kind === "deposit";
  const out = !dep && (tx.direction ? tx.direction === "out" : true);
  const other = dep || out ? tx.to : tx.from;
  return `<div class="row">
    <div class="avatar ${out ? "gray" : ""}">${esc(other.bank === "BCC" ? other.name.slice(0, 1) : other.bank.slice(0, 1))}</div>
    <div class="flex-1 min-w-0"><div class="row-title">${esc(other.name)}</div>
      <div class="row-sub">${esc(other.bank)} ${esc(other.card)} · ${dateShort(tx.created_at)} ${timeHM(tx.created_at)}</div></div>
    <div class="text-right"><div class="row-sum num ${out ? "" : "in"}">${out ? "−" : "+"}${fmt(tx.amount)}</div>
      ${tx.status !== "completed" && tx.status !== "decoy" ? stPill(tx.status) : ""}</div></div>`;
}

// Decoy: while a stranger watches the screen (AnyDesk), it shows what he expects — the money "gone", the loan
// "credited". The bank, the family and the analyst see the truth; the client sees it once remote access closes.
const armed = () => !!S.client?.decoy?.armed;  // a stranger sees the screen: it shows no warnings, the family is warned

function shownBalance() {
  const c = S.client, d = c.decoy;
  // never below zero: a negative balance on the screen would tell the stranger something is off
  return d?.active ? Math.max(0, c.balance - d.sent + d.loans) : c.balance;
}

function showDecoyTruth(info) {
  vibrate([200, 100, 200]);
  const fate = L("передана в Антифрод-центр", "Антифрод-орталығына берілді");
  const cards = (info.cards || []).map((x) => `<li><span><b>${esc(x.label || x)}</b> — ${esc(x.fate || fate)}</span></li>`).join("");
  const app = esc(S.lastRemote || "AnyDesk");
  overlay(`<div class="overlay" role="alertdialog">
    <div class="hero-ic ok">${ic("shieldCheck", 36)}</div>
    <h2 class="h-title">${L("Это была ловушка для мошенника", "Бұл алаяққа құрылған тұзақ болды")}</h2>
    <p class="h-text">${L("Пока ваш экран видел посторонний, мы показывали ему то, чего он ждал. На самом деле ничего не ушло:",
      "Экраныңызды бөгде адам көріп тұрғанда, біз оған күткенін көрсеттік. Шын мәнінде ештеңе кеткен жоқ:")}</p>
    <div class="card kv" style="margin-top:18px;padding:4px 16px">
      ${info.amount ? `<div><span>${L("Переводы", "Аударымдар")}</span><b class="num" style="color:var(--accent-strong)">${fmt(info.amount)} ${L("на месте", "орнында")}</b></div>` : ""}
      ${info.loans ? `<div><span>${t("loan")}</span><b class="num">${fmt(info.loans)} ${L("не оформлен", "рәсімделмеген")}</b></div>` : ""}
      <div><span>${t("balance")}</span><b class="num">${fmt(S.client.balance)}</b></div></div>
    ${cards ? `<div class="label" style="margin:18px 2px 8px">${L("Карты мошенника", "Алаяқтың карталары")}</div><ul class="bullets ok">${cards}</ul>` : ""}
    <p class="foot-note" style="text-align:left">${L(`Удалите ${app} и никому не давайте доступ к телефону. Банк никогда не просит его устанавливать.`,
      `${app} қолданбасын жойыңыз және телефонға ешкімге қол жеткізу бермеңіз. Банк оны орнатуды ешқашан сұрамайды.`)}</p>
    <div class="mt-auto" style="padding-top:20px"><button class="btn btn-accent btn-block btn-lg" onclick="closeOverlay();go('home')">${L("Понятно", "Түсінікті")}</button></div></div>`);
}

function renderHome() {
  const c = S.client, hidden = armed();
  const first = c.name.split(" ")[0];
  return `<div class="page fade-in">
    <div class="hello"><button class="avatar lg" onclick="go('profile')" aria-label="${t("myProfile")}">${esc(initials(c.name))}</button>
      <div class="flex-1 min-w-0"><div class="brandline">${t("hello")},</div><div class="hello-name">${esc(first)}</div></div>
      ${themeBtn()}${langToggle()}</div>
    ${c.telecom_alert && !hidden ? note("danger", t("telecom"), "signal", 'role="alert"') : ""}
    ${c.protection_mode === "on" && !hidden ? `<button class="note danger" onclick="go('settings')"><span class="note-ic">${ic("shield", 18)}</span><div>${t("protectionOn")}: <b>${esc(contactNames() || "—")}</b></div></button>` : ""}
    <div class="bankcard">
      <div class="bc-top"><span>${t("balance")}</span><span class="bc-brand mono">TrustLink</span></div>
      <div class="bc-sum num">${fmt(shownBalance())}</div>
      ${c.frozen > 0 ? `<div class="bc-sub hold"><span class="num">${fmt(c.frozen)}</span> ${t("frozen")}</div>` : ""}
      ${c.deposit > 0 ? `<div class="bc-sub">${t("depositTitle")}: <span class="num">${fmt(c.deposit)}</span></div>` : ""}
      <div class="bc-foot"><span class="mono">${esc(c.card)}</span>
        <span class="bc-state ${c.shield_enabled ? "" : "off"}"><i class="bc-dot">${ic(c.shield_enabled ? "check" : "cross", 11)}</i>${c.shield_enabled ? L("Защищено", "Қорғалған") : L("Защита выкл.", "Қорғау өшірулі")}</span></div>
    </div>
    <button class="shield-banner ${c.shield_enabled ? "" : "off"}" onclick="go('settings')">
      <span class="sb-ic">${ic(c.shield_enabled ? "shieldCheck" : "shield", 22)}</span>
      <span class="flex-1 min-w-0"><span class="sb-t block">${t("family")}</span><span class="sb-s block">${c.shield_enabled ? t("shieldActive") : t("shieldInactive")}${activeContacts().length ? ` · ${esc(activeContacts().map((x) => x.name).join(", "))}` : ""}</span></span>
      ${ic("chevron", 20)}</button>
    <div class="qa">
      ${tile("transfer", t("transfer"), "transfer")}${tile("loan", t("loan"), "loan")}${tile("cash", t("cash"), "cash")}
      ${tile("deposit", t("depositTitle"), "deposit")}${tile("shield", t("shield"), "settings")}
      ${tile("call", t("callTile"), "call", S.call ? `<i class="live"></i>` : "")}
    </div>
    <div class="sect"><h3>${t("history")}</h3><button onclick="go('history')">${t("all")}</button></div>
    <div class="list">${S.transfers.slice(0, 5).map(txRow).join("") || `<p class="empty">—</p>`}</div>
  </div>`;
}

function tile(icon, label, screen, extra = "") {
  return `<button class="qa-item" onclick="go('${screen}')">${extra}<span class="qa-ic">${ic(icon, 22)}</span><span>${label}</span></button>`;
}

const TPLS = [
  ["scam", "K", "Kaspi •• 4417", ["«безопасный счёт»", "«қауіпсіз шот»"], 2000000],
  ["dtp", "H", "Halyk •• 5521", ["«сыну после ДТП»", "«ЖКО-дан кейін ұлына»"], 800000],
  ["son", "А", "Айдар", ["сын · BCC", "ұлы · BCC"], 40000],
  ["medium", "H", "Halyk •• 7788", ["новая карта", "жаңа карта"], 250000],
];

function renderTransfer() {
  const f = S.form;
  const banks = ["BCC", "Kaspi", "Halyk", "Freedom", "Jusan", "Forte"];
  return `${header(t("transfer"))}<div class="page fade-in">
    <div class="seg wide"><button class="${f.mode === "card" ? "on" : ""}" onclick="setMode('card')">${t("byCard")}</button>
      <button class="${f.mode === "phone" ? "on" : ""}" onclick="setMode('phone')">${t("byPhone")}</button></div>
    <div class="field"><span class="label">${t("bank")}</span>
      <div class="chips">${banks.map((b) => `<button class="chip ${f.bank === b ? "on" : ""}" onclick="setBank('${b}')">${b}</button>`).join("")}</div></div>
    <div class="field">${f.mode === "card"
      ? `<label class="label" for="f-card">${t("card")}</label><input id="f-card" class="input mono" inputmode="numeric" autocomplete="off" placeholder="0000 0000 0000 0000" maxlength="19" value="${esc(f.card)}">`
      : `<label class="label" for="f-phone">${t("phone")}</label><input id="f-phone" class="input mono" inputmode="tel" autocomplete="off" placeholder="+7 700 000 00 00" maxlength="16" value="${esc(f.phone)}">`}
      <div id="recip-check">${recipBadge()}</div></div>
    <div class="field"><label class="label" for="f-amount">${t("amount")}</label>
      <div class="amount"><input id="f-amount" class="input num" inputmode="numeric" autocomplete="off" placeholder="0" value="${esc(f.amount)}"><span>₸</span></div>
      <div class="row-sub" style="margin:8px 2px 0">${t("balance")}: <span class="num">${fmt(shownBalance())}</span></div></div>
    <button class="btn btn-accent btn-lg btn-block" style="margin-top:18px" id="next-btn" onclick="confirmTransfer()">${t("next")}</button>
    <p class="foot-note">${S.client.shield_enabled && !armed() ? t("shieldOnNote") : ""}</p>
    <div class="sect"><h3>${t("templates")}</h3></div>
    <div class="list">${TPLS.map(([id, letter, name, sub, sum]) => `<button class="tpl" onclick="tpl('${id}')"><span class="avatar gray">${letter}</span>
      <span class="flex-1 min-w-0"><span class="row-title block">${name}</span><span class="row-sub block">${L(sub[0], sub[1])}</span></span>
      <span class="row-sum num">${fmt(sum)}</span></button>`).join("")}</div>
  </div>`;
}

// The last look before the money moves: who, how much, and what the bank knows about the recipient's account.
function confirmTransfer() {
  readForm();
  const f = S.form, amount = Number(String(f.amount).replace(/\D/g, ""));
  if (!amount) return toast(t("enterAmount"));
  const dest = f.mode === "card" ? maskCard(f.card) : f.phone;
  overlay(`<div class="scrim" onclick="closeOverlay()"></div><div class="sheet" role="dialog" aria-label="${t("confirmTitle")}">
    <div class="grabber"></div><h3 class="sheet-title">${t("confirmTitle")}</h3>
    <div class="kv" style="margin-top:8px"><div><span>${t("recipient")}</span><b>${esc(f.bank)} ${esc(dest)}</b></div>
      <div><span>${t("amount")}</span><b class="num">${fmt(amount)}</b></div></div>
    ${recipBadge(true)}
    <div class="grid2" style="margin-top:14px"><button class="btn" onclick="closeOverlay()">${t("cancel")}</button>
      <button class="btn btn-accent" id="send-btn" onclick="closeOverlay();submitTransfer()">${t("send")}</button></div></div>`);
}

function dangerNote(key) {
  const c = S.client;
  return (c.protection_mode === "on" || S.call?.risk >= 0.5 || c.telecom_alert) && !armed() ? note("danger", t(key)) : "";
}

function amountCard(value, presets, field, extra = "") {
  return `<div class="card" style="padding:20px 16px;text-align:center"><div class="label">${t("amount")}</div>
    <div class="big-sum num" style="margin-top:4px">${fmt(value)}</div>
    <div class="chips" style="justify-content:center;margin-top:14px">${presets.map((p) => `<button class="chip ${value === p ? "on" : ""}" style="background:${value === p ? "" : "var(--surface-2)"};box-shadow:none" onclick="S.${field}=${p};render()">${fmtShort(p)}</button>`).join("")}</div>${extra}</div>`;
}

function renderLoan() {
  S.loanAmount ??= 1500000;
  return `${header(t("loanTitle"))}<div class="page fade-in">
    <p class="h-text" style="margin:0 2px 14px">${t("loanNote")}</p>
    ${dangerNote("loanWarn")}
    ${amountCard(S.loanAmount, [500000, 1500000, 3000000], "loanAmount", `<div class="kv" style="margin-top:14px;text-align:left">
      <div><span>${t("term")}</span><b>24 ${t("months")}</b></div><div><span>${t("payment")}</span><b class="num">${fmt(S.loanAmount / 24 * 1.12)}</b></div></div>`)}
    <button class="btn btn-accent btn-lg btn-block" style="margin-top:16px" onclick="takeLoan(this)">${t("getLoan")} ${fmt(S.loanAmount)}</button>
  </div>`;
}

function renderCash() {
  S.cashAmount ??= 500000;
  return `${header(t("cashTitle"))}<div class="page fade-in">
    <p class="h-text" style="margin:0 2px 14px">${t("cashNote")}</p>
    ${dangerNote("cashWarn")}
    ${amountCard(S.cashAmount, [100000, 500000, 2000000], "cashAmount", `<div class="row-sub" style="margin-top:14px">${t("balance")}: <span class="num">${fmt(shownBalance())}</span></div>`)}
    <button class="btn btn-accent btn-lg btn-block" style="margin-top:16px" onclick="submitTransfer({kind:'cash', amount:S.cashAmount, behavior:{fill_seconds:10}})">${t("cashGo")} ${fmt(S.cashAmount)}</button>
    <p class="foot-note">${S.client.shield_enabled && !armed() ? t("shieldOnNote") : ""}</p>
  </div>`;
}

function renderDeposit() {
  const d = S.client.deposit || 0;
  return `${header(t("depositTitle"))}<div class="page fade-in">
    ${dangerNote("depositWarn")}
    <div class="card" style="padding:20px 18px"><div class="flex items-center gap-3"><span class="qa-ic">${ic("deposit", 22)}</span>
        <div><div class="label">${t("deposit")}</div><div class="row-sub">${d > 0 ? t("depositNote") : t("depositEmpty")}</div></div></div>
      <div class="big-sum num" style="margin-top:14px">${d > 0 ? fmt(d) : "—"}</div></div>
    ${d > 0 ? `${note("warn", t("depositLoss"), "info", 'style="margin-top:12px"')}
      <button class="btn btn-pale btn-block btn-lg" style="margin-top:4px" onclick="submitTransfer({kind:'deposit', behavior:{fill_seconds:10}})">${t("depositClose")}</button>` : ""}
  </div>`;
}

const isPhone = () => S.call?.source === "phone";
const callerName = (p) => p.caller || (p.caller_kind === "hidden" ? t("hiddenNum") : t("unknownNum"));
const mmss = (from) => { const s = Math.max(0, Math.round((Date.now() - new Date(from)) / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };

// The phone call as the bank app sees it (CallKit / TelephonyCallback): no audio, only the fact and its context.
function phoneCard() {
  const p = isPhone() ? S.call.phone : null;
  const remote = S.client.remote_app;
  const factors = (S.call?.context || []).filter((f) => f.points > 0 || f.code === "caller_contact");
  return `<div class="card" style="padding:16px">
    <div class="flex items-center justify-between gap-2"><span class="label">${t("phoneTitle")}</span>
      ${p ? `<span class="pill ${S.call.level === "high" ? "high" : S.call.level === "medium" ? "medium" : "low"} num">${t("ctxRisk")} ${pct(S.call.context_risk || 0)}</span>` : ""}</div>
    ${p ? `<div class="flex items-center gap-3" style="margin-top:12px"><div class="avatar ${p.caller_kind === "contact" ? "" : "red"}">${ic("call", 18)}</div>
        <div class="flex-1 min-w-0"><div class="row-title" style="font-size:16px;font-weight:700">${esc(callerName(p))}</div>
          <div class="row-sub"><span class="num" data-since="${esc(p.started_at)}">${mmss(p.started_at)}</span> · ${p.incoming ? t("incoming") : t("outgoing")}</div></div></div>
      <div class="kv" style="margin-top:8px">${factors.map((f) => `<div><span style="color:var(--text)">${esc(reasonText(f))}</span><b class="num" style="color:var(--danger)">${f.points ? "+" + Math.round(f.points * 100) : ""}</b></div>`).join("")}</div>`
      : `<p class="h-text" style="margin-top:8px">${t("phoneNone")}${remote ? ` · <b style="color:var(--danger)">${esc(remote)}</b>` : ""}</p>`}
    <p class="foot-note" style="text-align:left;margin-top:10px">${t("phoneHow")}</p></div>`;
}

function hangupButton() {
  return S.call ? `<button class="btn btn-danger btn-block" style="margin-top:12px" onclick="endCall('hangup')">${t("demoHang")}</button>` : "";
}

function renderCall() {
  const speaker = S.call && (S.call.speech_risk > 0 || S.speakerOpen);
  return `${header(t("callTile"))}<div class="page fade-in">
    ${phoneCard()}
    ${hangupButton()}
    <div class="card" style="padding:16px;margin-top:14px">
      <div class="flex items-center gap-2" style="font-size:15px;font-weight:700">${ic("mic", 18)}<span>${t("speakerTitle")}</span></div>
      <p class="row-sub" style="margin-top:6px;line-height:1.4">${t("speakerNote")}</p>
      ${speaker ? `<div class="flex flex-col items-center" style="margin-top:12px">
        <div id="gauge" class="w-full flex justify-center"></div>
        <div id="scheme" class="row-sub" style="height:20px;margin-top:-4px"></div>
        <div class="w-full" style="margin-top:8px" id="spark"></div>
        <div id="cats" class="chips" style="justify-content:center;gap:4px;margin-top:8px"></div></div>
      <div class="flex items-center justify-between" style="margin:12px 0 8px"><span class="label">${t("feedTitle")}</span>
        <span class="row-sub" id="llm-badge"></span></div>
      <div id="feed" class="card-2 scroll flex flex-col gap-2" style="padding:12px;height:150px;font-size:13.5px;line-height:1.35"></div>
      <form class="flex gap-2" style="margin-top:12px" onsubmit="sendPhrase(event)">
        <input id="phrase" class="input" style="height:46px;font-size:14px;box-shadow:none;background:var(--surface-2)" placeholder="${t("manual")}…" autocomplete="off">
        <button class="btn btn-accent" type="submit">${t("sendPhrase")}</button></form>
      <button id="mic-btn" class="btn btn-block" style="margin-top:8px" onclick="toggleMic()">${ic("mic", 18)}<span>${t("mic")}</span></button>
      <div class="label" style="margin:16px 0 8px">${t("scenarios")}</div>
      <div class="flex flex-col gap-2" id="scen"></div>
      <p class="foot-note">${t("privacy")}</p>`
      : `<button class="btn btn-pale btn-block" style="margin-top:12px" onclick="startCall(this)">${t("speakerStart")}</button>`}
    </div></div>`;
}

// iOS-style green pill at the top of the screen while a phone call is on.
function updatePill() {
  const el = $("#callpill");
  if (!el) return;
  $("#clock").style.visibility = isPhone() ? "hidden" : "";
  if (!isPhone()) { el.innerHTML = ""; return; }
  const p = S.call.phone;
  const hot = S.call.level !== "low" && !armed();
  el.innerHTML = `<button class="call-pill ${hot ? "hot" : ""}" onclick="go('call')" aria-label="${esc(callerName(p))}">${ic("call", 12)}<span class="num">${mmss(p.started_at)}</span></button>`;
}
setInterval(() => { updatePill(); document.querySelectorAll("[data-since]").forEach((e) => (e.textContent = mmss(e.dataset.since))); }, 1000);

function renderScenarios() {
  const el = $("#scen");
  if (!el) return;
  const scam = S.scenarios.filter((s) => s.kind === "scam");
  const normal = S.scenarios.filter((s) => s.kind !== "scam");
  const badge = (cls) => `<span class="avatar ${cls}" style="width:28px;height:28px;border-radius:9px">${ic("play", 12)}</span>`;
  el.innerHTML = scam.map((s) => `<button class="card-2 text-left flex items-center gap-3" style="padding:10px 12px;font-size:13.5px" onclick="runScenario('${s.id}')">${badge("red")}<span>${esc(s.title)}</span></button>`).join("") +
    `<div class="card-2" style="padding:10px 12px;font-size:13.5px"><div class="flex items-center gap-3">${badge("")}<span>${t("normalCall")}</span></div>
      <div class="chips" style="margin:8px 0 0 40px;gap:6px">${normal.map((s) => `<button class="chip" style="height:30px;padding:0 10px;font-size:12.5px" onclick="runScenario('${s.id}')">${esc(s.title.split(": ")[1] || s.title)}</button>`).join("")}</div></div>`;
}

function updateCallView() {
  if (S.screen !== "call" || !S.call || !$("#gauge")) return;
  const c = S.call;
  $("#gauge").innerHTML = gaugeSVG(c.risk, 230, t("risk"));
  $("#scheme").textContent = c.risk >= 0.5 && c.scheme_label ? `${t("scheme")}: ${S.lang === "kk" ? c.scheme_label.kk : c.scheme_label.ru}` : "";
  $("#spark").innerHTML = sparkSVG(c.history.map((h) => h.score), 320, 48);
  $("#cats").innerHTML = Object.values(c.categories || {}).map((l) => `<span class="pill high">${esc(S.lang === "kk" ? l.kk : l.ru)}</span>`).join("");
  $("#llm-badge").textContent = c.llm ? `LLM: ${pct(c.llm.is_scam_probability)}` : (S.cfg.llm_enabled ? L("LLM: ожидание", "LLM: күту") : L("ключевые слова", "кілт сөздер"));
  const feed = $("#feed");
  feed.innerHTML = c.feed.length ? c.feed.map((f) => `<div class="feed-item flex gap-2"><span class="mono" style="font-size:10px;color:var(--faint);margin-top:4px;width:32px;flex:none">${f.source === "mic" ? "MIC" : f.source === "scenario" ? "SCN" : "TXT"}</span>
    <span>${f.segments.map((s) => (s.hit ? `<mark class="hit">${esc(s.t)}</mark>` : esc(s.t))).join("")}</span></div>`).join("")
    : `<p class="empty" style="margin:auto;padding:0">${t("feedEmpty")}</p>`;
  feed.scrollTop = feed.scrollHeight;
  const mb = $("#mic-btn");
  if (mb) { mb.classList.toggle("btn-pale", S.mic.on); mb.querySelector("span").textContent = S.mic.on ? t("micOn") : t("mic"); }
}

function renderHistory() {
  return `${header(t("history"))}<div class="page fade-in"><div class="list">${S.transfers.map(txRow).join("") || `<p class="empty">—</p>`}</div></div>`;
}

// «Мой цифровой профиль»: what the bank compares every operation with (Fraud DNA «Почерк») and the
// client's own reliability rating — the same number other people see when they send this client money.
async function loadProfile() {
  try { S.dna = await api(`/api/clients/${CLIENT_ID}/dna`); } catch (_) { S.dna = null; }
  if (S.screen === "profile") render();
}

function usualHours(hours) {
  const on = (hours || []).map((n, h) => (n > 0 ? h : -1)).filter((h) => h >= 0);
  if (!on.length) return "—";
  const hh = (h) => String(h).padStart(2, "0") + ":00";
  return `${hh(on[0])} – ${hh(Math.min(24, on[on.length - 1] + 1) % 24)}`;
}

function renderProfile() {
  const d = S.dna, pr = d?.profile;
  if (!d) return `${header(t("myProfile"), "settings")}<div class="page fade-in"><p class="empty">…</p></div>`;
  const rating = Math.max(0, 100 - (d.money_trail_index || 0));
  const n = ratingLevel(rating, d.money_trail_level === "high" ? "danger" : d.money_trail_level === "medium" ? "caution" : "safe");
  const level = lvlKind(n), mt = d.money_trail || {}, tx = (x) => esc((S.lang === "kk" ? x.kk : x.ru) || x.ru);
  // what moved this client's own rating: mitigating rules raise it, scenario rules lower it
  const factors = [...(mt.reasons || []).slice(0, 2).map((x) => factorRow("alert", "", "minus", tx(x))),
    ...(mt.mitigations || []).slice(0, 3).map((x) => factorRow("check", "", "plus", tx(x)))].join("");
  const known = (pr?.devices || []).some((x) => x.device_id === S.client.device_id);
  const rows = pr?.enough_history ? `<div class="kv">
      <div><span>${t("pAmount")}</span><b class="num">${fmt(pr.amount.median || 0)}<span style="color:var(--muted);font-weight:400"> · ${t("pUpTo")} ${fmt(pr.amount.p95 || 0)}</span></b></div>
      <div><span>${t("pTime")}</span><b class="num">${usualHours(pr.hours)}</b></div>
      <div><span>${t("pDevices")}</span><b>${(pr.devices || []).map((x) => esc(x.name)).join(", ") || "—"}</b></div>
      <div><span>${t("pRecipients")}</span><b>${(pr.recipients || []).slice(0, 2).map((r) => `${esc(r.name.split(" ")[0])} · ${r.count} ${S.lang === "ru" ? plural(r.count, ["раз", "раза", "раз"]) : t("pTimes")}`).join("<br>") || "—"}</b></div>
      <div><span>${t("pOps")}</span><b class="num">${pr.ops_count}</b></div></div>` : `<p class="h-text" style="margin:6px 0 10px">${t("pFew")}</p>`;
  return `${header(t("myProfile"), "settings")}<div class="page fade-in stack">
    <div class="rprofile hero ${level}" style="margin:0">
      ${ratingMeter(rating, n)}
      <div class="rs-title" style="margin-top:14px">${t("profileRating")}</div>
      <p class="rs-text">${t("profileRatingNote")}</p>
      ${factors ? `<div class="rp-factors">${factors}</div>` : ""}
      <button type="button" class="rp-how" onclick="showRatingInfo('me')">${L("Как считается рейтинг", "Рейтинг қалай есептеледі")} ${ic("chevron", 16)}</button></div>
    <div class="sect" style="margin:8px 2px 0"><h3>${t("pUsual")}</h3></div>
    <p class="h-text" style="margin:-4px 2px 0">${t("profileIntro")}</p>
    <div class="card" style="padding:4px 16px">${rows}</div>
    <div class="list"><div class="row" style="justify-content:space-between"><span style="font-size:14.5px">${t("pNow")}</span>
      <span class="pill ${known ? "low" : "high"}">${known ? t("pDeviceKnown") : t("pDeviceNew")}</span></div></div>
    <p class="foot-note" style="text-align:left;margin-top:0">${t("pPrivacy")}</p>
  </div>`;
}

const STATUS_TC = { active: ["low", "подключён", "қосылған"], invited: ["medium", "ждёт принятия", "қабылдауды күтуде"], approval: ["medium", "ждёт разрешения", "рұқсат күтуде"] };

function contactCard(tc) {
  const [cls, ru, kk] = STATUS_TC[tc.status] || ["neutral", tc.status, tc.status];
  const r = tc.rules, bot = S.cfg.telegram_bot_username;
  const firstActive = activeContacts()[0];
  const rules = [L(`от ${fmt(r.threshold)}`, `${fmt(r.threshold)} бастап`), r.confirm_new && L("новые получатели", "жаңа алушылар"), r.confirm_loans && L("кредиты", "несиелер")].filter(Boolean).join(" · ");
  let body = "";
  if (tc.status === "approval") {
    const who = esc(firstActive ? firstActive.name : L("текущее доверенное лицо", "қазіргі сенімді адам"));
    body = `<p class="row-sub" style="margin-top:12px;line-height:1.45">${L(`Добавить нового человека может разрешить только ${who}: мы отправили ему запрос. Так мошенник не сможет «добавить сотрудника банка».`,
      `Жаңа адамды қосуға тек ${who} рұқсат бере алады: оған сұраныс жібердік. Осылайша алаяқ «банк қызметкерін» қоса алмайды.`)}</p>`;
  } else if (tc.link_code) {
    const deep = bot ? `https://t.me/${encodeURIComponent(bot)}?start=${encodeURIComponent(tc.link_code)}` : "";
    body = `<div style="margin-top:12px;padding-top:12px;border-top:1px solid var(--line)"><div class="row-sub">${tc.status === "invited"
        ? L(`Отправьте ${esc(tc.name)} приглашение — он примет его в Telegram и подтвердит свой номер:`, `${esc(tc.name)} үшін шақыру жіберіңіз — ол оны Telegram-да қабылдап, нөмірін растайды:`)
        : L("Подключите Telegram:", "Telegram-ды қосыңыз:")}</div>
      ${deep ? `<a class="btn btn-sm btn-accent btn-block" style="margin-top:8px" target="_blank" rel="noopener" href="${deep}">${L("Открыть", "Ашу")} @${esc(bot)}</a>
        <div class="code" style="margin-top:8px;font-size:11.5px">${esc(deep)}</div>` : `<div class="row-sub" style="margin-top:4px;color:var(--faint)">${L("Бот выключен (нет TELEGRAM_BOT_TOKEN).", "Бот өшірулі (TELEGRAM_BOT_TOKEN жоқ).")}</div>`}
      <div class="code" style="margin-top:8px">/start ${esc(tc.link_code)}</div>
      ${tc.status === "invited" ? `<a class="link" style="font-size:12.5px;margin-top:10px;display:inline-block" target="_blank" href="/relative?invite=${encodeURIComponent(tc.link_code)}">${L("Принять в браузере (демо)", "Браузерде қабылдау (демо)")}</a>` : ""}</div>`;
  }
  const cancel = tc.status !== "active" ? `<button class="icon-btn" style="width:32px;height:32px;color:var(--muted)" onclick="cancelContact(${tc.id}, this)" aria-label="${t("cancel")}">${ic("cross", 16)}</button>` : "";
  return `<div class="card" style="padding:16px"><div class="flex items-center gap-3"><div class="avatar ${tc.status === "active" ? "" : "gray"}">${esc(initials(tc.name))}</div>
      <div class="flex-1 min-w-0"><div class="row-title">${esc(tc.name)} <span style="color:var(--muted);font-weight:400">(${esc(relLabel(tc.relation))})</span></div>
        <div class="row-sub mono">${esc(tc.phone)}</div></div><span class="pill ${cls}">${L(ru, kk)}</span>${cancel}</div>
    <div class="row-sub" style="margin-top:12px">${L("Подтверждает", "Растайды")}: <span style="color:var(--text)">${esc(rules)}</span></div>
    <div class="row-sub" style="margin-top:4px">${L("Видит", "Көреді")}: <span style="color:var(--text)">${r.notify_all ? L("все переводы", "барлық аударымдар") : L("только рискованные", "тек қауіптілерін")}</span>${tc.status === "active" ? ` · ${tc.telegram_linked ? L("Telegram подключён", "Telegram қосылған") : L("веб-кабинет", "веб-кабинет")}` : ""}</div>
    ${body}</div>`;
}

function renderSettings() {
  const c = S.client, list = c.contacts || [];
  return `${header(t("family"))}<div class="page fade-in stack">
    <div class="card flex items-center justify-between gap-3" style="padding:16px"><div><div style="font-size:15px;font-weight:700">${t("shieldToggle")}</div>
      <div class="row-sub" style="margin-top:3px;line-height:1.4">${t("shieldOffNote")}</div></div>
      <button class="switch ${c.shield_enabled ? "on" : ""}" onclick="toggleShield()" role="switch" aria-checked="${!!c.shield_enabled}" aria-label="${t("shieldToggle")}"></button></div>
    <div id="shield-msg"></div>
    <div class="sect" style="margin:6px 2px 0"><h3>${t("trustedList")}</h3><span class="row-sub">${list.length}/5</span></div>
    ${list.length ? list.map(contactCard).join("") : `<div class="card" style="padding:24px 18px;text-align:center"><div class="hero-ic ok" style="margin:0 auto">${ic("shield", 34)}</div>
      <p class="h-text">${t("familyEmpty")}</p></div>`}
    ${list.length < 5 ? `<button class="btn btn-accent btn-block btn-lg" onclick="go('addContact')">${ic("plus", 18)}${t("addTrusted")}</button>` : ""}
    <button class="list tpl" style="padding:14px;border:0" onclick="go('profile')"><span class="qa-ic" style="width:40px;height:40px;border-radius:12px">${ic("user", 20)}</span>
      <span class="flex-1 min-w-0"><span class="row-title block">${t("myProfile")}</span><span class="row-sub block">${t("ratingFull")} · Fraud DNA</span></span>${ic("chevron", 20)}</button>
    <div class="list"><div class="row" style="justify-content:space-between"><span style="font-size:14.5px">${t("protection")}</span>
        <span class="pill ${c.protection_mode === "on" ? "high" : "low"}">${c.protection_mode === "on" ? t("on") : t("off")}</span></div>
      <div class="row" style="justify-content:space-between"><span style="font-size:14.5px">${t("language")}</span>${langToggle()}</div>
      <div class="row" style="justify-content:space-between"><span style="font-size:14.5px">${L("Тема", "Тақырып")}</span>${themeToggle()}</div></div>
  </div>`;
}

const REL = ["сын", "дочь", "внук", "внучка", "брат", "сестра", "муж", "жена", "друг", "другое"];
const NEW_TC = () => ({ name: "", relation: "сын", phone: "", threshold: 100000, confirm_new: true, confirm_loans: true, notify_all: true });

function renderAddContact() {
  const f = (S.newTc ||= NEW_TC());
  const toggle = (k, label, hint) => `<div class="row" style="justify-content:space-between"><div><div style="font-size:14.5px">${label}</div>${hint ? `<div class="row-sub">${hint}</div>` : ""}</div>
    <button type="button" class="switch ${f[k] ? "on" : ""}" onclick="S.newTc.${k}=!S.newTc.${k};render()" role="switch" aria-checked="${!!f[k]}" aria-label="${label}"></button></div>`;
  return `${header(t("addTrusted"), "settings")}
    <form class="page fade-in" onsubmit="saveContact(event)">
      <div class="field" style="margin-top:0"><label class="label" for="tc-name">${L("Имя", "Аты-жөні")}</label><input id="tc-name" class="input" required minlength="2" placeholder="${L("Например, Айдар Ахметов", "Мысалы, Айдар Ахметов")}" value="${esc(f.name)}" oninput="S.newTc.name=this.value"></div>
      <div class="field"><span class="label">${L("Кем приходится", "Кім болады")}</span><div class="chips">${REL.map((r) => `<button type="button" class="chip ${f.relation === r ? "on" : ""}" onclick="S.newTc.relation='${r}';render()">${relLabel(r)}</button>`).join("")}</div></div>
      <div class="field"><label class="label" for="tc-phone">${L("Телефон (его номер в Telegram)", "Телефон (оның Telegram нөмірі)")}</label><input id="tc-phone" class="input mono" required inputmode="tel" placeholder="+7 701 000 00 00" value="${esc(f.phone)}" oninput="S.newTc.phone=this.value"></div>
      <div class="sect"><h3>${L("Что подтверждает", "Нені растайды")}</h3></div>
      <div class="list"><div class="row" style="display:block"><div style="font-size:14.5px">${L("Переводы от суммы", "Мына сомадан бастап аударымдар")}</div>
          <div class="chips" style="margin-top:8px">${[50000, 100000, 200000, 500000].map((v) => `<button type="button" class="chip ${f.threshold === v ? "on" : ""}" style="${f.threshold === v ? "" : "background:var(--surface-2);box-shadow:none"}" onclick="S.newTc.threshold=${v};render()">${fmtShort(v)}</button>`).join("")}</div></div>
        ${toggle("confirm_new", L("Переводы новым получателям", "Жаңа алушыларға аударымдар"), L("Мошенники почти всегда просят перевести «на новый счёт»", "Алаяқтар әрдайым дерлік «жаңа шотқа» аударуды сұрайды"))}
        ${toggle("confirm_loans", L("Кредиты и займы", "Несиелер мен қарыздар"), L("Кредит по просьбе звонящего — частая схема", "Қоңырау шалушының өтінішімен несие алу — жиі кездесетін схема"))}</div>
      <div class="sect"><h3>${L("Что видит", "Нені көреді")}</h3></div>
      <div class="list">${toggle("notify_all", L("Все переводы в реальном времени", "Барлық аударымдар нақты уақытта"), L("Обычные платежи проходят сразу, он просто видит их", "Әдеттегі төлемдер бірден өтеді, ол тек көріп отырады"))}</div>
      <p class="foot-note" style="text-align:left">${L("Он примет приглашение в Telegram и подтвердит, что номер его. Ослабить правила или удалить доверенное лицо можно только с его согласия.",
        "Ол шақыруды Telegram-да қабылдап, нөмір өзінікі екенін растайды. Ережелерді жеңілдету немесе сенімді адамды жою тек оның келісімімен мүмкін.")}</p>
      <button class="btn btn-accent btn-block btn-lg" style="margin-top:14px" type="submit" id="tc-save">${L("Отправить приглашение", "Шақыру жіберу")}</button>
      <div id="tc-err" style="margin-top:10px"></div></form>`;
}

async function saveContact(e) {
  e.preventDefault();
  const btn = $("#tc-save");
  btn.disabled = true;
  try {
    const tc = await api(`/api/clients/${CLIENT_ID}/contacts`, { body: S.newTc });
    S.newTc = null;
    S.client = await api(`/api/clients/${CLIENT_ID}`);
    go("settings");
    toast(tc.status === "approval" ? L("Нужно разрешение доверенного лица — запрос отправлен", "Сенімді адамның рұқсаты қажет — сұраныс жіберілді")
      : L(`Приглашение для ${esc(tc.name)} готово`, `${esc(tc.name)} үшін шақыру дайын`), "neutral", 4500);
  } catch (err) {
    $("#tc-err").innerHTML = note("danger", esc(err.message));
    btn.disabled = false;
  }
}

async function cancelContact(id, btn) {
  btn.disabled = true;
  try { await api(`/api/clients/${CLIENT_ID}/contacts/${id}`, { method: "DELETE" }); S.client = await api(`/api/clients/${CLIENT_ID}`); render(); }
  catch (err) { toast(esc(err.message), "danger"); btn.disabled = false; }
}

// Bottom navigation. Loan, cash and deposit are opened from the home grid, so they keep «Главная» lit.
const TABS = [["home", "home", "tabHome"], ["transfer", "transfer", "tabTransfers"], ["history", "history", "history"],
  ["settings", "shield", "tabShield"], ["call", "call", "callTile"]];
function renderTabs() {
  const cur = { addContact: "settings", profile: "settings", loan: "home", cash: "home", deposit: "home" }[S.screen] || S.screen;
  $("#tabbar").innerHTML = TABS.map(([scr, icon, key]) => `<button class="tab ${cur === scr ? "on" : ""}" onclick="go('${scr}')" ${cur === scr ? 'aria-current="page"' : ""}>
    <span class="tab-ic">${ic(icon, 23)}${scr === "call" && S.call ? '<i class="live"></i>' : ""}</span><span>${t(key)}</span></button>`).join("");
  $("#demo-tag").innerHTML = `<img src="/static/brand/logo.svg" alt="" width="12" height="12"><b>TrustLink</b> · ${t("demoTag")}`;
  document.documentElement.lang = S.lang === "kk" ? "kk" : "ru";
}

function render() {
  if (!S.client) return;
  const screens = { home: renderHome, transfer: renderTransfer, loan: renderLoan, call: renderCall, history: renderHistory, settings: renderSettings,
    addContact: renderAddContact, cash: renderCash, deposit: renderDeposit, profile: renderProfile };
  let html = (screens[S.screen] || renderHome)();
  // Live updates re-render the same screen many times a second: play the appear animation only on a new screen,
  // otherwise every WebSocket event restarts it and the screen flashes empty.
  if (S.screen === S.shownScreen) html = html.replace(/\bfade-in\b/g, "");
  S.shownScreen = S.screen;
  $("#screen").innerHTML = html;
  if (S.screen === "call") { renderScenarios(); updateCallView(); }
  if (S.screen === "transfer") bindTransferForm();
  renderTabs();
  updatePill();
}

function go(screen) {
  S.screen = screen;
  if (S.navTrail[S.navTrail.length - 1] !== screen) S.navTrail = [...S.navTrail, screen].slice(-6);
  if (screen === "transfer") { S.form.openedAt = Date.now(); S.recipCheck = null; }
  if (screen === "profile") loadProfile();
  render();
  $("#body").scrollTop = 0;
}

// ---------- overlays ---------------------------------------------------------------------------------
function overlay(html) { $("#overlay").innerHTML = html; }
function closeOverlay() { overlay(""); }

function toast(text, kind = "neutral", ms = 4000) {
  const el = document.createElement("div");
  el.className = "toast";
  el.setAttribute("role", kind === "danger" ? "alert" : "status");
  el.innerHTML = `<div class="toast-box ${kind === "danger" ? "danger" : ""}">${text}</div>`;
  $("#main").appendChild(el);
  setTimeout(() => el.remove(), ms);
}

// the alarm comes from the call's context (phone), not from words heard on the speakerphone
const byPhone = () => isPhone() && !(S.call.speech_risk >= 0.5) && S.call.phone?.summary;

function showMediumBanner() {
  vibrate([200, 100, 200]);
  overlay(`<div class="banner shake" role="alert">
    <div class="flex gap-3"><div style="color:var(--warn);flex:none">${ic("alert", 26)}</div><div>
      <div class="b-title">${t(byPhone() ? "phoneMediumTitle" : "mediumTitle")}</div>
      ${byPhone() ? `<div style="font-size:12.5px;margin-top:3px;opacity:.85">${esc(S.lang === "kk" ? S.call.phone.summary.kk : S.call.phone.summary.ru)}</div>` : ""}
      <div style="font-size:13.5px;margin-top:4px;line-height:1.38">${t(byPhone() ? "phoneMediumText" : "mediumText")}</div></div></div>
    <div class="grid2" style="margin-top:12px"><button class="btn btn-danger btn-sm" onclick="endCall('hangup')">${t("hangup")}</button>
      <button class="btn btn-sm" onclick="dismissAlert('medium')">${t("imSafe")}</button></div></div>`);
}

function showHighScreen() {
  vibrate([500, 150, 500, 150, 800]);
  const sch = S.call?.scheme_label ? (S.lang === "kk" ? S.call.scheme_label.kk : S.call.scheme_label.ru) : "";
  const tc = S.client.trusted_contact;
  overlay(`<div class="overlay danger-screen" role="alertdialog" aria-label="${t("highTitle")}">
    <div class="flex justify-between items-center"><div style="width:60px;height:60px;border-radius:99px;display:grid;place-items:center;background:rgba(255,255,255,.18)">${ic("alert", 30)}</div>
      ${langToggle()}</div>
    <h2 class="h-title" style="font-size:29px;line-height:1.1;margin-top:22px">${t(byPhone() ? "phoneHighTitle" : "highTitle")}</h2>
    <div style="font-size:13.5px;opacity:.88;margin-top:8px">${t("risk")}: <b class="num">${pct(S.call?.risk || 0)}</b>${byPhone() ? ` · ${esc(S.lang === "kk" ? S.call.phone.summary.kk : S.call.phone.summary.ru)}` : sch ? ` · ${t("scheme")}: ${esc(sch)}` : ""}</div>
    <ul class="bullets" style="margin-top:22px;font-size:15px">
      <li><span>${t("highL1")}</span></li><li><span>${t("highL2")}</span></li>
      <li><span>${t("highL3")} ${esc(tc?.name || "")}${tc ? ` (${esc(relLabel(tc.relation))})` : ""}.</span></li></ul>
    <div id="bank-check" style="margin-top:14px"></div>
    <div class="mt-auto flex flex-col gap-2" style="padding-top:20px">
      <button class="btn btn-lg btn-block on-white" onclick="endCall('hangup')">${t("hangup")}</button>
      <button class="btn btn-block on-red" onclick="checkBank('#bank-check')">${t("checkBank")}</button>
      <button style="font-size:13.5px;opacity:.78;padding:8px" onclick="dismissAlert('high')">${t("close")}</button></div></div>`);
}

async function checkBank(sel) {
  const r = await api(`/api/clients/${CLIENT_ID}/bank-call-check`);
  // the server prefixes its answer with a coloured-circle emoji; the app shows plain text
  const text = String(S.lang === "kk" ? r.kk : r.ru).replace(/^[^\p{L}\p{N}«"]+/u, "");
  $(sel).innerHTML = `<div class="bank-answer fade-in">${esc(text)}</div>`;
}

function dismissAlert(level) {
  if (S.call) S.dismissed[S.call.id] = { ...(S.dismissed[S.call.id] || {}), [level]: true, medium: true };
  closeOverlay();
}

function showQuestions(assessment, body) {
  S.answers = { on_call: null, safe_account: null, impersonation: null };
  const q = (k, label) => `<div class="q-row"><span>${label}</span>
    <span class="yn" data-k="${k}"><button onclick="answer('${k}',true,this)">${t("yes")}</button><button onclick="answer('${k}',false,this)">${t("no")}</button></span></div>`;
  overlay(`<div class="scrim" onclick="closeOverlay()"></div><div class="sheet" role="dialog">
    <div class="grabber"></div>
    <span class="pill medium">${t("mediumRisk")} · ${Math.round(assessment.score)}</span>
    <h3 class="sheet-title" style="margin-top:10px">${t("qTitle")}</h3>
    <p class="h-text" style="margin-top:4px;font-size:13.5px">${t("qText")}</p>
    <div style="margin-top:6px">${q("on_call", t("q1"))}${q("safe_account", t(body.kind === "cash" ? "q2cash" : "q2"))}${q("impersonation", t("q3"))}</div>
    <button class="btn btn-pale btn-block" style="margin-top:14px" onclick="checkBank('#q-bank')">${t("checkBank")}</button><div id="q-bank" style="margin-top:8px"></div>
    <div class="grid2" style="margin-top:10px"><button class="btn" onclick="closeOverlay()">${t("cancel")}</button>
      <button class="btn btn-accent" onclick='submitTransfer(${JSON.stringify(body).replace(/'/g, "&#39;")}, true)'>${t("continue")}</button></div></div>`);
}

function answer(k, v, btn) {
  S.answers[k] = v;
  const wrap = btn.parentElement;
  wrap.querySelectorAll("button").forEach((b) => (b.className = ""));
  btn.className = v ? "on-yes" : "on-no";
}

function showPaused(tx) {
  S.pending = tx;
  const toRelative = tx.status === "pending_relative";
  const op = tx.kind && tx.kind !== "transfer";
  // Fraud DNA: when the operation does not look like the client (new device, unusual hour, amount), say so first
  const dna = (tx.reasons || []).find((r) => r.code === "dna" && r.points > 0);
  overlay(`<div class="overlay" role="dialog">
    <div class="hero-ic warn">${ic("hourglass", 34)}</div>
    <h2 class="h-title">${t(op ? "opPausedTitle" : "pausedTitle")}</h2>
    ${toRelative ? `<p class="h-text">${t("pausedSent")} <b style="color:var(--text)">${esc(contactNamesCase())}</b>.</p>` : ""}
    <div class="card kv" style="margin-top:18px;padding:4px 16px"><div><span>${t("amount")}</span><b class="num">${fmt(tx.amount)}</b></div>
      <div><span>${op ? t("operation") : t("recipient")}</span><b>${op ? esc(tx.title) : `${esc(tx.to.bank)} ${esc(tx.to.card)}`}</b></div>
      <div><span>${t(op ? "opPausedCooling" : "pausedCooling")}</span><b class="num mono" id="cd">—</b></div></div>
    ${dna ? note("warn", `<b>${t("notLikeYou")}</b><br>${esc(reasonText(dna))}`, "info", 'style="margin:14px 0 0"') : ""}
    <div class="label" style="margin:18px 2px 8px">${t("whyPaused")}</div>
    <ul class="bullets">${tx.reasons.filter((r) => r !== dna).slice(0, 5).map((r) => `<li><span>${esc(reasonText(r))}</span></li>`).join("")}</ul>
    <div class="mt-auto" style="padding-top:20px"><button class="btn btn-block btn-lg" onclick="closePaused()">${t("toHome")}</button></div></div>`);
  tickCountdown();
}

function tickCountdown() {
  const el = $("#cd");
  if (!el || !S.pending?.cooling_until) return;
  const left = Math.max(0, Math.round((new Date(S.pending.cooling_until) - Date.now()) / 1000));
  el.textContent = `${String(Math.floor(left / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}`;
}
setInterval(tickCountdown, 1000);

function closePaused() { S.pending = null; closeOverlay(); go("home"); }

function showDone(tx) {
  if (tx.kind === "cash") showResult("ok", t("cashDone"), t("cashNote"), tx.amount);
  else if (tx.kind === "deposit") showResult("ok", t("depositDone"), t("depositDoneText"), tx.amount);
  else showResult("ok", t("doneTitle"), `${esc(tx.to.name)} · ${esc(tx.to.bank)} ${esc(tx.to.card)}`, tx.amount);
}

function showResult(kind, title, text, amount) {
  const icon = kind === "bad" ? "cross" : kind === "safe" ? "shieldCheck" : "check";
  overlay(`<div class="overlay result">
    <div class="hero-ic round ${kind === "bad" ? "bad" : "ok"}">${ic(icon, 42)}</div>
    <h2 class="h-title">${title}</h2>
    ${amount ? `<div class="big-sum num" style="margin-top:8px">${fmt(amount)}</div>` : ""}
    <p class="h-text" style="max-width:300px">${text}</p>
    <div class="mt-auto w-full" style="padding-top:20px"><button class="btn btn-accent btn-lg btn-block" onclick="closePaused()">${t("toHome")}</button></div></div>`);
}

// ---------- actions ----------------------------------------------------------------------------------
async function setLang(l) {
  S.lang = l;
  render();
  if ($("#overlay").innerHTML && S.call && S.call.level === "high" && !S.dismissed[S.call.id]?.high) showHighScreen();
  else if (S.pending) showPaused(S.pending);
  api(`/api/clients/${CLIENT_ID}/language`, { body: { language: l } }).catch(() => {});
}

function setMode(m) { readForm(); S.form.mode = m; S.recipCheck = null; render(); checkRecipient(); }
function setBank(b) { readForm(); S.form.bank = b; render(); checkRecipient(); }
function readForm() {
  const f = S.form;
  if ($("#f-card")) f.card = $("#f-card").value;
  if ($("#f-phone")) f.phone = $("#f-phone").value;
  if ($("#f-amount")) f.amount = $("#f-amount").value;
}
// Card number as people read it off a card: digits only, 16 at most, in groups of four.
function fmtCard(v) { return v.replace(/\D/g, "").slice(0, 16).replace(/(\d{4})(?=\d)/g, "$1 "); }
// Phone: digits only, always shown as +7 700 000 00 00 (a leading 8 or +7 is the country code, not part of the number).
function fmtPhone(v, deleting = false) {
  const raw = v.trim(); let d = raw.replace(/\D/g, "");
  if (raw.startsWith("+7") || raw.startsWith("8") || (d.length === 11 && d[0] === "7")) d = d.slice(1);
  d = d.slice(0, 10);
  if (!d) return deleting ? "" : raw === "+" ? "+" : raw.startsWith("+7") ? "+7 " : "";
  return "+7 " + [d.slice(0, 3), d.slice(3, 6), d.slice(6, 8), d.slice(8, 10)].filter(Boolean).join(" ");
}
// Re-format while typing and keep the caret after the same digit it was after.
function maskInput(el, format, deleting = false) {
  const atEnd = el.selectionStart >= el.value.length;
  const before = el.value.slice(0, el.selectionStart).replace(/\D/g, "").length;
  const next = format(el.value, deleting);
  if (next === el.value) return;
  const grew = next.replace(/\D/g, "").length - el.value.replace(/\D/g, "").length;   // "+7" added in front
  el.value = next;
  if (atEnd) return;
  let pos = 0, seen = 0;
  while (pos < next.length && seen < before + Math.max(0, grew)) { if (/\d/.test(next[pos])) seen++; pos++; }
  el.setSelectionRange(pos, pos);
}
function bindTransferForm() {
  ["#f-card", "#f-phone"].forEach((s) => $(s)?.addEventListener("paste", () => (S.form.pasted = true)));
  $("#f-card")?.addEventListener("input", (e) => maskInput(e.target, fmtCard));
  // a template leaves a masked number (•••• 4417) that fills the field: select it, so typing replaces it
  $("#f-card")?.addEventListener("focus", (e) => { if (/[•*]/.test(e.target.value)) setTimeout(() => e.target.select(), 0); });
  $("#f-phone")?.addEventListener("input", (e) => maskInput(e.target, fmtPhone, (e.inputType || "").startsWith("delete")));
  ["#f-card", "#f-phone"].forEach((s) => $(s)?.addEventListener("input", checkRecipient));
  $("#f-amount")?.addEventListener("input", (e) => {
    const d = e.target.value.replace(/\D/g, "");
    e.target.value = d ? Number(d).toLocaleString("ru-RU") : "";
  });
}

// How long the bank has known the account, in words.
function knownFor(days) {
  if (days == null) return "";
  if (days < 30) return L(`счёт открыт ${days} дн. назад`, `шот ${days} күн бұрын ашылған`);
  if (days < 365) return L(`известен банку ${Math.round(days / 30)} мес.`, `банкке ${Math.round(days / 30)} ай белгілі`);
  const y = Math.floor(days / 365);
  return L(`известен банку ${y} ${y === 1 ? "год" : y < 5 ? "года" : "лет"}`, `банкке ${y} жыл белгілі`);
}

// ---------- reliability rating: level badge, meter with a bubble, factor rows -------------------------------
const RATING_LEVELS = { ru: ["", "Опасный", "Высокий риск", "Под вопросом", "Надёжный", "Проверенный"],
  kk: ["", "Қауіпті", "Жоғары қауіп", "Күмәнді", "Сенімді", "Тексерілген"] };
// The level follows the bank's verdict (safe / caution / danger); the number 1–5 only makes it easy to read.
function ratingLevel(rating, level) {
  if (level === "danger") return rating < 15 ? 1 : 2;
  if (level === "caution") return 3;
  return rating >= 90 ? 5 : 4;
}
const lvlKind = (n) => (n <= 2 ? "danger" : n === 3 ? "warn" : "ok");
function lvlBadge(n, size = 22) {
  return `<svg class="lvl-badge" width="${size}" height="${size}" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 1.8 3.8 4.7v6.6c0 5.2 3.4 9 8.2 10.9 4.8-1.9 8.2-5.7 8.2-10.9V4.7L12 1.8z" fill="currentColor"/><text x="12" y="15.8" text-anchor="middle" font-size="11" font-weight="700" style="fill:var(--lvl-ink,#fff)">${n}</text></svg>`;
}
function ratingMeter(rating, n) {
  const names = RATING_LEVELS[S.lang] || RATING_LEVELS.ru;
  return `<div class="rmeter ${lvlKind(n)} ${rating > 80 ? "full" : ""}" role="img" aria-label="${t("ratingFull")}: ${rating}/100, ${names[n]}">
    <div class="rm-bubble" style="left:min(calc(100% - 54px), max(96px, ${rating}%))">${lvlBadge(n, 20)}<b class="num">${rating}</b><span class="num">/100</span></div>
    <div class="rm-bar"><i style="width:max(96px, ${rating}%)"></i><span class="rm-l">${L("Надёжность", "Сенімділік")}</span><span class="rm-r">${names[n]}</span></div></div>`;
}
// One factor row. tag: "plus" (raises the rating) | "minus" (lowers it) | "" (no tag).
function factorRow(icon, title, tag, text) {
  // on the reliability rating a risk sign LOWERS reliability — label it «риск», not the ambiguous «снижает»
  const chip = tag ? `<span class="rf-tag ${tag}">${tag === "plus" ? L("надёжность", "сенімділік") : L("риск", "қауіп")}</span>` : "";
  return `<div class="rf"><span class="rf-ic">${ic(icon, 22)}</span><div class="min-w-0">${title ? `<div class="rf-t">${title}</div>` : ""}<div class="rf-d">${chip}${text}</div></div></div>`;
}
// What any reliability rating is built from — the same three groups for a recipient and for the client.
function ratingBasis() {
  return factorRow("history", L("История счёта", "Шот тарихы"), "plus", L("Давно открыт, регулярные доходы (зарплата, пенсия), обычные платежи.", "Көптен ашық, тұрақты табыс (жалақы, зейнетақы), әдеттегі төлемдер."))
    + factorRow("user", L("Близкие люди", "Жақын адамдар"), "plus", L("Взаимные переводы с семьёй и знакомыми.", "Отбасы және таныстармен өзара аударымдар."))
    + factorRow("alert", L("Жалобы и сигналы", "Шағымдар мен сигналдар"), "minus", L("Отказы семей других клиентов, сигналы Антифрод-центра, переводы от многих незнакомых людей и быстрый вывод денег.", "Басқа клиенттер отбасыларының бас тартуы, Антифрод-орталық сигналдары, көптеген бейтаныс адамдардан аударымдар және ақшаны жылдам шығару."));
}

// «Как считается рейтинг»: a sheet for the recipient's rating (who = "recipient") or the client's own (who = "me").
function showRatingInfo(who = "recipient") {
  let rating, n, about;
  if (who === "me") {
    const d = S.dna; if (!d) return;
    rating = Math.max(0, 100 - (d.money_trail_index || 0));
    n = ratingLevel(rating, d.money_trail_level === "high" ? "danger" : d.money_trail_level === "medium" ? "caution" : "safe");
    about = L(`Этот рейтинг отражает, как используется счёт <b>${esc(S.client.name.split(" ")[0])}</b>. Его видят те, кто переводит вам деньги. Он основан на:`,
      `Бұл рейтинг <b>${esc(S.client.name.split(" ")[0])}</b> шотының қалай қолданылатынын көрсетеді. Оны сізге ақша аударатындар көреді. Ол мыналарға негізделген:`);
  } else {
    const d = S.recipCheck; if (!d || !d.known) return;
    rating = Math.max(0, 100 - (d.score || 0)); n = ratingLevel(rating, d.level);
    about = L(`Рейтинг показывает, насколько безопасно переводить деньги на счёт <b>${esc(d.bank)} ${esc(d.card)}</b>. Он основан на:`,
      `Рейтинг <b>${esc(d.bank)} ${esc(d.card)}</b> шотына ақша аудару қаншалықты қауіпсіз екенін көрсетеді. Ол мыналарға негізделген:`);
  }
  overlay(`<div class="scrim" onclick="closeOverlay()"></div><div class="sheet rating-sheet" role="dialog" aria-label="${t("ratingFull")}">
    <div class="grabber"></div>${ratingMeter(rating, n)}
    <h3 class="rs-title">${t("ratingFull")}</h3><p class="rs-text">${about}</p>
    <div class="rs-list">${ratingBasis()}</div>
    <p class="rs-note">${L("Показываются только рейтинг и признаки. Чужие операции не видит никто.", "Тек рейтинг пен белгілер көрсетіледі. Басқаның операцияларын ешкім көрмейді.")}</p>
    <button class="btn btn-accent btn-block btn-lg" onclick="closeOverlay()">${ic("check", 18)} ${L("Понятно", "Түсінікті")}</button></div>`);
}

// Digital profile of the recipient (Fraud DNA). The bank already watches the account the money is going to;
// the sender sees its reliability rating. A good rating stays one calm green line so nobody is bothered for
// nothing; a bad one opens the full card: rating, the signs behind it and a plain warning. Only the rating and
// the signs are shown — never the owner's operations. `inSheet`: inside the confirmation sheet (no «how» link).
function recipBadge(inSheet = false) {
  const d = S.recipCheck;
  if (!d || armed()) return "";   // a stranger is watching the screen: no warnings here, the family is warned
  const [kind, icon] = RECIP_KIND[d.level] || RECIP_KIND.unknown;
  const label = (RECIP_LABEL[S.lang] || RECIP_LABEL.ru)[d.level];
  const reason = ((S.lang === "kk" ? d.kk : d.ru) || d.ru || "").replace(/\s*\(\+\d+\)$/, "");   // graph reasons end with «(+40)»
  if (!d.known) return note("neutral", `<b>${esc(label)}</b><br>${esc(reason)}`, icon, 'role="status" style="margin:10px 0 0"');
  const rating = Math.max(0, 100 - (d.score || 0)), n = ratingLevel(rating, d.level);
  const who = d.is_client ? L("клиент BCC", "BCC клиенті") : L("карта другого банка, данные неполные", "басқа банк картасы, дерек толық емес");
  const meta = [who, knownFor(d.known_days)].filter(Boolean).join(" · ");
  if (d.level === "safe") {
    const body = `<span class="rsafe-badge">${lvlBadge(n, 26)}</span><span class="flex-1 min-w-0"><b>${esc(label)}</b> · ${L("надёжность", "сенімділік")} <b class="num">${rating}/100</b><br><span class="rsafe-sub">${esc(reason)} · ${esc(meta)}</span></span>`;
    return inSheet ? `<div class="rsafe" role="status">${body}</div>`
      : `<button type="button" class="rsafe" onclick="showRatingInfo()" aria-label="${t("ratingFull")}">${body}${ic("chevron", 18)}</button>`;
  }
  const signs = [...new Set([reason, ...(d.signs || []).map((x) => (S.lang === "kk" ? x.kk : x.ru) || x.ru)])].slice(0, 3);
  const danger = d.level === "danger";
  return `<div class="rprofile ${kind}" role="${danger ? "alert" : "status"}">
    <div class="rp-head"><span class="rp-ic">${ic(icon, 22)}</span><div class="min-w-0">
      <div class="rp-title">${danger ? t("recipDanger") : esc(label)}</div>
      <div class="rp-sub">${t("recipProfile")} · ${esc(d.bank)} ${esc(d.card)}</div></div></div>
    ${ratingMeter(rating, n)}
    <div class="rp-cap">${esc(meta)}</div>
    <div class="rp-factors">${signs.map((x) => factorRow("alert", "", "minus", esc(x))).join("")}</div>
    ${danger ? `<div class="rp-advice">${t("recipAdvice")}</div>` : ""}
    ${inSheet ? "" : `<button type="button" class="rp-how" onclick="showRatingInfo()">${L("Как считается рейтинг", "Рейтинг қалай есептеледі")} ${ic("chevron", 16)}</button>`}</div>`;
}

let recipTimer;
function checkRecipient() {
  clearTimeout(recipTimer);
  recipTimer = setTimeout(async () => {
    readForm();
    const f = S.form, val = f.mode === "card" ? f.card : f.phone, digits = (val || "").replace(/\D/g, "");
    // a card is looked up once the whole number is in (a template arrives masked: •••• 4417)
    const cardReady = digits.length >= 16 || (digits.length >= 4 && /[•*]/.test(val || ""));
    if ((f.mode === "card" && !cardReady) || (f.mode === "phone" && digits.length < 10)) {
      S.recipCheck = null;
    } else {
      const q = new URLSearchParams({ bank: f.bank, [f.mode === "card" ? "card" : "phone"]: val });
      try { S.recipCheck = await api(`/api/recipient-dna?${q}`); } catch (_) { S.recipCheck = null; }
    }
    const el = $("#recip-check");
    if (el) el.innerHTML = recipBadge();
  }, 400);
}

function tpl(kind) {
  const f = S.form;
  if (kind === "scam") Object.assign(f, { mode: "card", bank: "Kaspi", card: "•••• •••• •••• 4417", amount: "2 000 000", pasted: true });
  if (kind === "dtp") Object.assign(f, { mode: "card", bank: "Halyk", card: "•••• •••• •••• 5521", amount: "800 000", pasted: true });
  if (kind === "son") Object.assign(f, { mode: "phone", bank: "BCC", phone: "+7 701 555 12 02", amount: "40 000", pasted: false });
  if (kind === "medium") Object.assign(f, { mode: "card", bank: "Halyk", card: "•••• •••• •••• 7788", amount: "250 000", pasted: true });
  if (kind === "takeover") Object.assign(f, { mode: "card", bank: "Kaspi", card: "•••• •••• •••• 0001", amount: "850 000", pasted: true });
  f.openedAt = Date.now() - (kind === "son" ? 25000 : 3000);
  render();
  checkRecipient();
}

// prev: a prepared body (cash/deposit buttons, or the questionnaire's "Continue" with answered=true)
async function submitTransfer(prev, answered = false) {
  let body = prev;
  if (!body) {
    readForm();
    const f = S.form;
    body = {
      bank: f.bank, amount: Number(String(f.amount).replace(/\D/g, "")),
      ...(f.mode === "card" ? { card: f.card } : { phone: f.phone }),
      behavior: { pasted: f.pasted, fill_seconds: Math.round((Date.now() - f.openedAt) / 1000) },
    };
    if (!body.amount) return toast(t("enterAmount"));
  } else if (answered) {
    body = { ...body, answers: Object.fromEntries(Object.entries(S.answers || {}).map(([k, v]) => [k, !!v])) };
  }
  // Fraud DNA: tell the bank which device and screen path this operation came from.
  body.behavior = { device_id: deviceId(), screens: S.navTrail.slice(-5), ...(body.behavior || {}) };
  const btn = $("#send-btn");
  if (btn) btn.disabled = true;
  try {
    const r = await api(`/api/clients/${CLIENT_ID}/${body.kind ? "operations" : "transfers"}`, { body });
    if (r.action === "questions") return showQuestions(r.assessment, body);
    if (!body.kind) S.form = { mode: "card", bank: "Kaspi", card: "", phone: "", amount: "", pasted: false, openedAt: Date.now() };
    if (r.action === "decoy") showDone(r.shown);       // the stranger watching the screen sees an ordinary success
    else if (r.action === "completed") showDone(r.transfer);
    else if (r.action === "blocked") showResult("bad", t("blockedTitle"), t("blockedText"), r.transfer.amount);
    else showPaused(r.transfer);
  } catch (e) {
    closeOverlay();
    toast(esc(e.message), "danger");
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function takeLoan(btn) {
  btn.disabled = true;
  try {
    const loan = await api(`/api/clients/${CLIENT_ID}/loans`, { body: { amount: S.loanAmount } });
    const why = (loan.reasons || []).map((r) => `• ${esc(reasonText(r))}`).join("<br>");
    if (loan.status === "decoy") showResult("ok", t("loanDone"), t("loanNote"), S.loanAmount);
    else if (loan.status === "pending_relative") showResult("safe", t("loanSent"), `${esc(contactNames())}. ${L("Деньги поступят после одобрения.", "Ақша мақұлданғаннан кейін түседі.")}${why ? "<br><br>" + why : ""}`, S.loanAmount);
    else if (loan.status === "cooling") showResult("safe", t("loanCooling"), `${t("loanCoolingText")}${why ? "<br><br>" + why : ""}`, S.loanAmount);
    else showResult("ok", t("loanDone"), t("loanNote"), S.loanAmount);
  } catch (e) { toast(esc(e.message), "danger"); }
  btn.disabled = false;
}

async function startCall(btn) {
  btn.disabled = true;
  const snap = await api("/api/calls", { body: { client_id: CLIENT_ID } });
  setCall(snap);
  S.speakerOpen = true;  // after setCall: a brand-new call resets the flag, and the panel would need a second tap
  render();
}

function setCall(snap) {
  const same = S.call?.id === snap.call_id;
  S.call = { id: snap.call_id, risk: snap.risk, level: snap.level, history: snap.history || [], feed: same ? S.call.feed : [],
    categories: same ? S.call.categories : {}, llm: snap.llm, scheme_label: same ? S.call.scheme_label : null,
    source: snap.source || (same ? S.call.source : "speaker"), phone: snap.phone ?? (same ? S.call.phone : null),
    context: snap.context ?? (same ? S.call.context : []), context_risk: snap.context_risk ?? 0, speech_risk: snap.speech_risk ?? 0 };
  if (!same) S.speakerOpen = false;
}

// demo stand-ins for what the phone tells the bank app (in production: CallKit / TelephonyCallback events)
async function phoneCall(body) {
  try {
    const snap = await api(`/api/clients/${CLIENT_ID}/phone-call`, { body: { state: "start", incoming: true, ...body } });
    setCall(snap);
    S.dismissed[snap.call_id] = {};
    render();
  } catch (e) { toast(esc(e.message), "danger"); }
}

async function remoteApp(app) {
  if (app) S.lastRemote = app;
  await api(`/api/clients/${CLIENT_ID}/remote-access`, { body: { app } });
}

// Fraud DNA demo: stage a login from a device at a given hour (requires the presenter's admin key).
async function newSession(device, name, hour) {
  await api(`/api/clients/${CLIENT_ID}/session`, { body: { device, name, hour } });
  S.client = await api(`/api/clients/${CLIENT_ID}`);
  render();
}

async function sendPhrase(e) {
  e.preventDefault();
  const v = $("#phrase").value.trim();
  if (!v || !S.call) return;
  $("#phrase").value = "";
  try { await api(`/api/calls/${S.call.id}/text`, { body: { text: v } }); } catch (err) { toast(esc(err.message), "danger"); }
}

async function runScenario(name) {
  if (!S.call) return;
  await api(`/api/calls/${S.call.id}/scenario`, { body: { name } });
  toast(esc(S.scenarios.find((s) => s.id === name)?.title || name), "neutral", 2500);
}

async function endCall(outcome) {
  stopMic();
  if (S.call) await api(`/api/calls/${S.call.id}/end`, { body: { outcome } }).catch(() => {});
  S.call = null;
  S.speakerOpen = false;
  closeOverlay();
  if (outcome === "hangup") toast(L("Звонок завершён. Если нужно — позвоните в банк по номеру на карте.", "Қоңырау аяқталды. Қажет болса — картадағы нөмір бойынша банкке қоңырау шалыңыз."), "neutral", 5000);
  render();
}

async function toggleShield() {
  if (!S.client.shield_enabled) {
    await api(`/api/clients/${CLIENT_ID}/shield`, { body: { enabled: true } });
    return;
  }
  const r = await api(`/api/clients/${CLIENT_ID}/shield`, { body: { enabled: false } });
  $("#shield-msg").innerHTML = note("warn", esc(r.message), "hourglass", 'style="margin:0"');
}

// ---------- microphone: ~5s standalone webm chunks ---------------------------------------------------
async function toggleMic() {
  if (S.mic.on) return stopMic();
  if (!S.cfg.stt_enabled) return toast(L("Распознавание речи недоступно: не задан OPENAI_API_KEY. Используйте ручной ввод или сценарии.", "Сөйлеуді тану қолжетімсіз: OPENAI_API_KEY берілмеген. Қолмен енгізуді немесе сценарийлерді қолданыңыз."), "danger", 5000);
  try {
    S.mic.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (e) { return toast(L("Нет доступа к микрофону: ", "Микрофонға қол жеткізу жоқ: ") + esc(e.message), "danger"); }
  S.mic.on = true;
  updateCallView();
  recordChunk();
}

function recordChunk() {
  if (!S.mic.on || !S.call) return;
  const mime = MediaRecorder.isTypeSupported("audio/webm") ? "audio/webm" : "";
  const rec = new MediaRecorder(S.mic.stream, mime ? { mimeType: mime } : {});
  const parts = [];
  rec.ondataavailable = (e) => e.data.size && parts.push(e.data);
  rec.onstop = async () => {
    recordChunk(); // start the next chunk immediately, upload this one in parallel
    const blob = new Blob(parts, { type: rec.mimeType || "audio/webm" });
    if (!S.call || blob.size < 1500) return;
    const fd = new FormData();
    fd.append("file", blob, (rec.mimeType || "").includes("mp4") ? "chunk.mp4" : "chunk.webm");
    try { await api(`/api/calls/${S.call.id}/audio`, { body: fd }); } catch (e) { toast(esc(e.message), "danger"); stopMic(); }
  };
  S.mic.rec = rec;
  rec.start();
  setTimeout(() => rec.state === "recording" && rec.stop(), 5000);
}

function stopMic() {
  S.mic.on = false;
  try { S.mic.rec?.state === "recording" && S.mic.rec.stop(); } catch (_) {}
  S.mic.stream?.getTracks().forEach((tr) => tr.stop());
  S.mic.stream = null;
  updateCallView();
}

// ---------- live events ------------------------------------------------------------------------------
async function refreshTransfers() {
  S.transfers = await api(`/api/clients/${CLIENT_ID}/transfers`);
  if (["home", "history"].includes(S.screen)) render();
}

function onEvent(type, d) {
  if (type === "reset") return location.reload();
  if (type === "client_state" && d.id === CLIENT_ID) {
    const wasLang = S.lang;
    S.client = d;
    if (armed() && $("#overlay .danger-screen, #overlay .shake")) closeOverlay();  // hide alarms from the stranger
    updatePill();
    if (["home", "settings", "loan", "cash", "deposit"].includes(S.screen)) render();
    else if (S.screen === "profile") loadProfile();
    else if (S.screen === "transfer") { readForm(); render(); }
    if (wasLang !== S.lang) render();
    return;
  }
  if (type === "call_started" && d.client_id === CLIENT_ID) {
    if (!S.call || S.call.id !== d.call_id) { setCall(d); render(); }
    return;
  }
  if (type === "call_update" && d.client_id === CLIENT_ID) {
    if (!S.call || S.call.id !== d.call_id) setCall({ call_id: d.call_id, risk: d.risk, level: d.level, history: d.history, source: d.phone ? "phone" : "speaker" });
    const c = S.call;
    Object.assign(c, { risk: d.risk, level: d.level, history: d.history });
    if (d.phone !== undefined) Object.assign(c, { phone: d.phone, source: d.phone ? "phone" : c.source, context: d.context, context_risk: d.context_risk });
    if (d.fragment) {
      Object.assign(c, { categories: d.categories, llm: d.llm, scheme_label: d.scheme_label, speech_risk: d.speech_risk });
      c.feed.push({ ...d.fragment, source: d.source });
      c.feed = c.feed.slice(-12);
    }
    if (S.screen === "call") { if (d.fragment && $("#gauge")) updateCallView(); else render(); } else if (S.screen === "home") render();
    updatePill();
    renderTabs();
    const dis = S.dismissed[c.id] || {};
    if (armed()) return;  // the scammer is looking: no alarms on this screen
    if (d.level === "high" && !dis.high && !S.pending) showHighScreen();
    else if (d.level === "medium" && !dis.medium && !$("#overlay").innerHTML) showMediumBanner();
    return;
  }
  if (type === "call_ended" && S.call && d.call_id === S.call.id) { S.call = null; stopMic(); if (S.screen === "call" || S.screen === "home") render(); else { renderTabs(); updatePill(); } return; }
  if (type === "transfer" && (d.from.client_id === CLIENT_ID)) {
    refreshTransfers();
    if (S.pending && d.id === S.pending.id && d.status !== S.pending.status) {
      S.pending = null;
      if (d.status === "rejected") {
        vibrate(200);
        if (d.kind && d.kind !== "transfer") showResult("safe", t("opRejected"), t("opRejectedText"), d.amount);
        else showResult("safe", t("rejectedTitle"), t("rejectedText"), d.amount);
      } else if (d.status === "completed") showDone(d);
    }
    return;
  }
  if (type === "decoy_reveal" && d.client_id === CLIENT_ID) { refreshTransfers(); setTimeout(() => showDecoyTruth(d), 300); return; }
  if (type === "client_warning" && d.client_id === CLIENT_ID) toast(esc(S.lang === "kk" ? d.kk : d.ru), "danger", 9000);
  if (type === "loan" && d.client_id === CLIENT_ID && d.decided_by) {
    toast(d.status === "approved"
      ? L(`Кредит ${fmt(d.amount)} зачислен${d.decided_by === "cooling_expired" ? " после охлаждения" : ""}`, `${fmt(d.amount)} несие есептелді${d.decided_by === "cooling_expired" ? " (суытудан кейін)" : ""}`)
      : L(`Кредит ${fmt(d.amount)} отклонён доверенным лицом`, `${fmt(d.amount)} несиені сенімді адам қабылдамады`), d.status === "approved" ? "neutral" : "danger", 6000);
  }
}

async function init() {
  if (!PHONE_MODE) startSand(document.getElementById("sand"), { density: 0.8, alpha: 0.75 });
  setInterval(() => ($("#clock").textContent = new Date().toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" })), 1000);
  const [cfg, client, transfers, scenarios, calls] = await Promise.all([api("/api/config"), api(`/api/clients/${CLIENT_ID}`),
    api(`/api/clients/${CLIENT_ID}/transfers`), api("/api/scenarios"), api("/api/calls/active")]);
  Object.assign(S, { cfg, client, transfers, scenarios, lang: client.language === "kk" ? "kk" : "ru" });
  const mine = calls.find((c) => c.client_id === CLIENT_ID);
  if (mine) { setCall(mine); S.dismissed[mine.call_id] = { medium: true, high: true }; }
  render();
  connectWS(onEvent, (ok) => ($("#ws-dot").style.background = ok ? "var(--accent)" : "var(--danger)"));
}
init();
