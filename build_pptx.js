// Hackathon defence deck for BCC Shield — 16:9, dark premium, brand green. Run: node build_pptx.js
const pptxgen = require("pptxgenjs");
const p = new pptxgen();
p.defineLayout({ name: "W", width: 13.333, height: 7.5 });
p.layout = "W";
p.author = "BCC Shield";
p.title = "BCC Shield — защита пенсионеров от телефонных мошенников";

const W = 13.333, H = 7.5, M = 0.7;
const C = {
  bg: "0D0D0C", card: "17181A", card2: "211F1C", line: "2E2E2A",
  text: "ECEBE6", muted: "9E9B93", faint: "6E6B64",
  green: "2FD27A", greenDim: "123A27", greenText: "6FE0A6",
  red: "FF6A5C", redText: "FF9087", redDim: "3A1512",
  warn: "F1C05A", warnDim: "332A10",
};
const HEAD = "Calibri", BODY = "Calibri";

function newShadow() { return { type: "outer", color: "000000", blur: 14, offset: 4, angle: 90, opacity: 0.4 }; }
function bg(s) { s.background = { color: C.bg }; }
function eyebrow(s, t, x = M, y = 0.5) {
  s.addText(t.toUpperCase(), { x, y, w: 11, h: 0.3, fontFace: BODY, fontSize: 12.5, color: C.green, charSpacing: 3, bold: true, isTextBox: true, margin: 0 });
}
function title(s, t, o = {}) {
  s.addText(t, { x: M, y: o.y ?? 0.88, w: o.w ?? (W - 2 * M), h: o.h ?? 1.3, fontFace: HEAD, fontSize: o.size ?? 33, bold: true, color: o.color ?? C.text, isTextBox: true, margin: 0, valign: "top", lineSpacingMultiple: 1.0 });
}
function card(s, x, y, w, h, fill = C.card) {
  s.addShape(p.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: C.line, width: 1 }, rectRadius: 0.11, shadow: newShadow() });
}
function text(s, t, o) { s.addText(t, Object.assign({ fontFace: BODY, color: C.text, isTextBox: true, margin: 0, valign: "top" }, o)); }
function logo(s, x, y, sz = 0.78) {
  s.addShape(p.ShapeType.roundRect, { x, y, w: sz, h: sz, fill: { color: C.greenDeep || "0D9F6E" }, line: { type: "none" }, rectRadius: sz * 0.26 });
  s.addText("✓", { x, y: y - 0.02, w: sz, h: sz, fontFace: HEAD, fontSize: sz * 46, bold: true, color: "FFFFFF", align: "center", valign: "middle", isTextBox: true, margin: 0 });
}
function foot(s, t) {
  s.addText(t, { x: M, y: H - 0.52, w: W - 2 * M, h: 0.3, fontFace: BODY, fontSize: 10, color: C.faint, isTextBox: true, margin: 0 });
}
function stat(s, x, y, w, num, label, color) {
  text(s, num, { x, y, w, h: 1.2, fontFace: HEAD, fontSize: 56, bold: true, color, align: "left", margin: 0 });
  text(s, label, { x, y: y + 1.15, w, h: 0.7, fontSize: 14, color: C.muted, align: "left" });
}

// ---------- 1. Cover ----------
let s = p.addSlide(); bg(s);
logo(s, M, 0.7, 0.9);
text(s, "V ITU Hackathon 2026  ·  кейс Банка ЦентрКредит", { x: M + 1.15, y: 0.92, w: 9, h: 0.4, fontSize: 14, color: C.green, bold: true });
text(s, "BCC Shield", { x: M, y: 2.5, w: 11.5, h: 1.5, fontFace: HEAD, fontSize: 76, bold: true, color: C.text, margin: 0 });
text(s, "Семейная защита пенсионеров от телефонных мошенников", { x: M, y: 4.0, w: 11, h: 0.8, fontSize: 24, color: C.muted });
// three keyword chips
const kws = ["Подключает семью до перевода", "Приманка ловит карты дропов", "Fraud DNA: почерк + денежный след"];
kws.forEach((k, i) => {
  const cw = 3.75, gx = M + i * (cw + 0.2);
  s.addShape(p.ShapeType.roundRect, { x: gx, y: 5.15, w: cw, h: 0.95, fill: { color: C.card }, line: { color: C.line, width: 1 }, rectRadius: 0.1 });
  text(s, k, { x: gx + 0.22, y: 5.15, w: cw - 0.44, h: 0.95, fontSize: 13.5, color: C.text, valign: "middle" });
});
text(s, "Команда <<НАЗВАНИЕ КОМАНДЫ>>", { x: M, y: H - 0.85, w: 7, h: 0.4, fontSize: 14, color: C.muted });
text(s, "bcc-shield.onrender.com", { x: W - M - 5, y: H - 0.85, w: 5, h: 0.4, fontSize: 14, color: C.green, align: "right", fontFace: "Consolas" });
s.addNotes("Здравствуйте. Мы — BCC Shield. Мошенник звонит «из банка» и уговаривает пенсионера самого перевести деньги. Мы подключаем к этому моменту семью — ещё до перевода — и добавляем Fraud DNA, который ловит дропов и захват аккаунта.");

// ---------- 2. Problem ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Проблема");
title(s, "Казахстанцы сами отдают деньги мошенникам");
stat(s, M, 2.5, 4, "45 млрд ₸", "потеряно из-за телефонных мошенников в 2024 году", C.redText);
stat(s, M + 4.6, 2.5, 4, "98 %", "случаев: жертва сама передала данные или деньги", C.text);
card(s, 8.7, 2.5, W - M - 8.7, 2.5);
text(s, "Банк видит обычную операцию", { x: 8.95, y: 2.75, w: 3.5, h: 0.5, fontSize: 17, bold: true, color: C.text });
text(s, "Клиент сам вошёл в приложение, сам взял кредит и сам подтвердил перевод. Классическому антифроду не за что зацепиться.", { x: 8.95, y: 3.3, w: 3.55, h: 1.6, fontSize: 14, color: C.muted, lineSpacingMultiple: 1.1 });
foot(s, "Источник: МВД РК (finratings.kz). Формулировка — как в README проекта");
s.addNotes("45 млрд тенге за год, и в 98% случаев человек отдаёт деньги сам. Для банка это выглядит как нормальная операция — поэтому обычный антифрод её пропускает.");

// ---------- 3. Idea / Solution ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Идея");
title(s, "Мошенник уговаривает одного. BCC Shield подключает семью.", { size: 30, h: 1.0 });
const pil = [
  ["01", "Видит звонок", "Незнакомый номер, 12 минут, открыт AnyDesk. Без записи разговора — iOS CallKit / Android."],
  ["02", "Останавливает деньги", "Перевод, кредит, наличные и закрытие депозита ждут решения семьи."],
  ["03", "Зовёт семью сразу", "Сыну в Telegram ещё во время звонка — до перевода. Этого не делает ни один банк."],
  ["04", "Ловит дропов", "Приманка при AnyDesk, граф переводов, Национальный Антифрод-центр, Fraud DNA."],
];
pil.forEach((c, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const cw = (W - 2 * M - 0.4) / 2, ch = 1.9;
  const x = M + col * (cw + 0.4), y = 2.3 + row * (ch + 0.35);
  card(s, x, y, cw, ch);
  text(s, c[0], { x: x + 0.28, y: y + 0.25, w: 1.2, h: 0.6, fontFace: HEAD, fontSize: 24, bold: true, color: C.green });
  text(s, c[1], { x: x + 1.3, y: y + 0.26, w: cw - 1.6, h: 0.5, fontSize: 18, bold: true, color: C.text });
  text(s, c[2], { x: x + 1.3, y: y + 0.78, w: cw - 1.6, h: 1.0, fontSize: 13.5, color: C.muted, lineSpacingMultiple: 1.08 });
});
s.addNotes("Четыре вещи: видим факт звонка без записи, ставим деньги на паузу, зовём семью ещё во время звонка, и ловим сеть дропов. Дальше — как это работает по шагам.");

// ---------- 4. How it works (flow) ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Как это работает");
title(s, "От звонка до решения семьи");
const steps = [
  ["Звонок", "Телефон сообщает банку: незнакомый номер, 12 минут"],
  ["Риск", "Контекст звонка и сигнал оператора. 50% — жёлтый, 80% — красный"],
  ["Пауза", "Перевод, кредит, наличные и депозит ждут"],
  ["Семья", "Запрос сыну в Telegram. Нет ответа — 5 минут охлаждения"],
  ["Граф", "Отклонённая карта → вся сеть → Антифрод-центр"],
];
const sw = (W - 2 * M - 4 * 0.5) / 5;
steps.forEach((st, i) => {
  const x = M + i * (sw + 0.5), y = 2.6, h = 2.3;
  card(s, x, y, sw, h, i === 2 ? C.greenDim : C.card);
  text(s, String(i + 1).padStart(2, "0"), { x: x + 0.2, y: y + 0.22, w: sw - 0.4, h: 0.4, fontFace: "Consolas", fontSize: 13, bold: true, color: C.green });
  text(s, st[0], { x: x + 0.2, y: y + 0.7, w: sw - 0.4, h: 0.5, fontSize: 18, bold: true, color: C.text });
  text(s, st[1], { x: x + 0.2, y: y + 1.25, w: sw - 0.4, h: 1.0, fontSize: 12, color: C.muted, lineSpacingMultiple: 1.05 });
  if (i < 4) text(s, "→", { x: x + sw + 0.05, y: y + 0.8, w: 0.4, h: 0.6, fontSize: 22, bold: true, color: C.faint, align: "center" });
});
card(s, M, 5.3, (W - 2 * M - 0.4) / 2, 1.3);
text(s, "Обычная жизнь не страдает", { x: M + 0.25, y: 5.5, w: 5.5, h: 0.4, fontSize: 16, bold: true, color: C.green });
text(s, "Звонит сын — риск 0. Перевод сыну 40 000 ₸ проходит сразу.", { x: M + 0.25, y: 5.95, w: 5.5, h: 0.6, fontSize: 13, color: C.muted });
card(s, M + (W - 2 * M - 0.4) / 2 + 0.4, 5.3, (W - 2 * M - 0.4) / 2, 1.3);
text(s, "Разговор не записываем", { x: M + (W - 2 * M - 0.4) / 2 + 0.65, y: 5.5, w: 5.5, h: 0.4, fontSize: 16, bold: true, color: C.text });
text(s, "iOS CallKit и Android дают только факт звонка. Сигнал операторов — пилот Нацбанка РК.", { x: M + (W - 2 * M - 0.4) / 2 + 0.65, y: 5.95, w: 5.5, h: 0.6, fontSize: 13, color: C.muted });
s.addNotes("Пять шагов. Ключевой — пауза: деньги не уходят, пока семья не решит. И обычная жизнь не страдает: звонок сына или перевод сыну проходят мгновенно.");

// ---------- 5. Decoy ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Новое: режим приманки");
title(s, "Мошенник видит «перевод выполнен». Деньги остаются у Сауле", { size: 29, h: 1.0 });
const d = [
  ["«Установите AnyDesk»", "Экран видит мошенник — поэтому тревог на нём нет. Семью предупреждаем."],
  ["Перевод «выполнен»", "Деньги на месте. Номер карты мошенник ввёл сам — он уходит в Антифрод-центр."],
  ["«Не дошло, вот другая карта»", "Ловим и её. Один звонок сдаёт сеть дропов."],
  ["AnyDesk закрыт", "Сауле видит правду: «Это была ловушка»."],
];
d.forEach((c, i) => {
  const y = 2.4 + i * 0.95;
  text(s, String(i + 1).padStart(2, "0"), { x: M, y: y + 0.05, w: 0.7, h: 0.5, fontFace: "Consolas", fontSize: 15, bold: true, color: C.green });
  text(s, c[0], { x: M + 0.8, y, w: 6.2, h: 0.45, fontSize: 16.5, bold: true, color: C.text });
  text(s, c[1], { x: M + 0.8, y: y + 0.42, w: 6.4, h: 0.5, fontSize: 13, color: C.muted });
});
card(s, 8.1, 2.4, W - M - 8.1, 3.8, C.card);
text(s, "Поймано приманкой", { x: 8.4, y: 2.7, w: 4.3, h: 0.4, fontSize: 15, color: C.muted });
text(s, "2 карты", { x: 8.4, y: 3.1, w: 4.3, h: 1.0, fontFace: HEAD, fontSize: 52, bold: true, color: C.green });
text(s, "за один звонок — обе заморожены и переданы в Национальный Антифрод-центр. Банк БЦК замораживает свою карту, на карты Kaspi / Halyk закрывает переводы клиентов.", { x: 8.4, y: 4.4, w: 4.4, h: 1.6, fontSize: 13.5, color: C.text, lineSpacingMultiple: 1.1 });
foot(s, "Только при открытом удалённом доступе. Подменный экран требует согласования с юристами банка и НБРК");
s.addNotes("Если мошенник смотрит на экран через AnyDesk, мы показываем ему «перевод выполнен», а деньги остаются. Номер карты он диктует сам — и мы ловим всю его сеть дропов за один звонок.");

// ---------- 6. Fraud DNA ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Новое: BCC Fraud DNA");
title(s, "Два слоя: как клиент действует и куда идут деньги", { size: 30 });
card(s, M, 2.35, 5.3, 1.35);
text(s, "Почерк", { x: M + 0.25, y: 2.5, w: 5, h: 0.4, fontSize: 17, bold: true, color: C.text });
text(s, "Как клиент действует относительно своей нормы: устройство, время, сумма, навигация. Ловит захват аккаунта.", { x: M + 0.25, y: 2.92, w: 4.9, h: 0.75, fontSize: 12.5, color: C.muted, lineSpacingMultiple: 1.05 });
card(s, M, 3.9, 5.3, 1.35);
text(s, "Денежный след", { x: M + 0.25, y: 4.05, w: 5, h: 0.4, fontSize: 17, bold: true, color: C.text });
text(s, "Откуда и куда идут деньги: доходы, оборот, транзит, граф связей. Ловит дроп, транзит и организатора.", { x: M + 0.25, y: 4.47, w: 4.9, h: 0.75, fontSize: 12.5, color: C.muted, lineSpacingMultiple: 1.05 });
card(s, M, 5.45, 5.3, 1.2, C.card2);
text(s, "Захват аккаунта · почерк 91 / 100", { x: M + 0.25, y: 5.6, w: 5, h: 0.4, fontFace: "Consolas", fontSize: 12.5, bold: true, color: C.green });
text(s, "Новое устройство, 03:00, 850 000 ₸ вместо 5–60 тыс — пауза без звонка.", { x: M + 0.25, y: 6.02, w: 4.9, h: 0.6, fontSize: 12.5, color: C.text });
// 2x2 role matrix
const mx = 6.7, my = 2.6, cw = (W - M - mx - 0.3) / 2, ch = 1.75;
text(s, "Роль — по сочетанию слоёв. Индексы не смешиваем.", { x: mx, y: 2.15, w: W - M - mx, h: 0.35, fontSize: 12.5, color: C.muted });
const cells = [
  ["Обычный клиент", C.card, C.muted], ["Возможный дроп", C.redDim, C.redText],
  ["Возможная жертва", C.warnDim, C.warn], ["Карта арендована", C.redDim, C.redText],
];
const axis = [["СЛЕД НИЗКИЙ", mx + cw / 2], ["СЛЕД ВЫСОКИЙ", mx + cw + 0.3 + cw / 2]];
axis.forEach(([t, cx]) => text(s, t, { x: cx - 1, y: my - 0.02, w: 2, h: 0.3, fontFace: "Consolas", fontSize: 10, color: C.faint, align: "center" }));
cells.forEach((c, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = mx + col * (cw + 0.3), y = my + 0.35 + row * (ch + 0.25);
  s.addShape(p.ShapeType.roundRect, { x, y, w: cw, h: ch, fill: { color: c[1] }, line: { color: C.line, width: 1 }, rectRadius: 0.1 });
  text(s, c[0], { x: x + 0.15, y, w: cw - 0.3, h: ch, fontSize: 16, bold: true, color: c[2], align: "center", valign: "middle" });
});
foot(s, "Оценка риска с объяснениями, не приговор. Заморозку и сигнал в АФЦ принимает аналитик. Пол, язык и регион в оценку не входят");
s.addNotes("Fraud DNA — два независимых слоя. Почерк: это он или не он. Денежный след: как используется счёт. Их сочетание даёт роль — жертва, дроп, арендованная карта, организатор. Захват аккаунта мы ловим вообще без звонка.");

// ---------- 7. vs Kaspi ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Отличие от рынка");
title(s, "У Kaspi семья подтверждает сумму. У нас — видит мошенника", { size: 29 });
const rows = [
  ["Когда срабатывает", "Крупное снятие, международный перевод", "12 минут на звонке, кредит → перевод, карта-дроппер"],
  ["Когда узнаёт семья", "В момент операции", "Ещё во время звонка: «у мамы подозрительный звонок»"],
  ["Что видит сын", "Операцию и две кнопки", "Почему: схема, риск звонка, «на карту переводили 5 незнакомых»"],
  ["После отказа", "Операция отменена", "Карта помечена в графе — защищены все клиенты БЦК"],
];
const tx = M, ty = 2.5, c0 = 3.0, c1 = 4.2, c2 = W - 2 * M - c0 - c1;
text(s, "", { x: tx, y: ty, w: c0, h: 0.4 });
text(s, "KASPI · С ОКТЯБРЯ 2025", { x: tx + c0, y: ty, w: c1, h: 0.4, fontFace: "Consolas", fontSize: 12, color: C.faint, bold: true });
text(s, "BCC SHIELD", { x: tx + c0 + c1, y: ty, w: c2, h: 0.4, fontFace: "Consolas", fontSize: 12, color: C.green, bold: true });
rows.forEach((r, i) => {
  const y = ty + 0.55 + i * 1.05;
  s.addShape(p.ShapeType.line, { x: tx, y: y - 0.1, w: W - 2 * M, h: 0, line: { color: C.line, width: 1 } });
  text(s, r[0], { x: tx, y, w: c0 - 0.2, h: 0.9, fontSize: 14.5, bold: true, color: C.text, valign: "middle" });
  text(s, r[1], { x: tx + c0, y, w: c1 - 0.2, h: 0.9, fontSize: 13, color: C.muted, valign: "middle" });
  text(s, r[2], { x: tx + c0 + c1, y, w: c2, h: 0.9, fontSize: 13, color: C.text, valign: "middle" });
});
foot(s, "Kaspi: digitalbusiness.kz, 03.10.2025. У БЦК такой функции пока нет");
s.addNotes("Kaspi смотрит на сумму и тип операции, и семья узнаёт в момент перевода. Мы зовём семью ещё во время звонка и показываем, ПОЧЕМУ это мошенник. А отказ защищает всех клиентов банка через граф.");

// ---------- 8. Quality ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Качество");
title(s, "Проверяем на разметке, а не на словах");
card(s, M, 2.4, 6.4, 3.4);
text(s, "ДЕНЕЖНЫЙ СЛЕД · python -m app.eval", { x: M + 0.3, y: 2.65, w: 6, h: 0.4, fontFace: "Consolas", fontSize: 12.5, bold: true, color: C.green });
text(s, "11/11", { x: M + 0.3, y: 3.1, w: 2.9, h: 1.3, fontFace: HEAD, fontSize: 60, bold: true, color: C.text });
text(s, "сценариев распознано", { x: M + 0.3, y: 4.35, w: 2.9, h: 0.4, fontSize: 13, color: C.muted });
text(s, "100%", { x: M + 3.3, y: 3.1, w: 3, h: 1.3, fontFace: HEAD, fontSize: 60, bold: true, color: C.green });
text(s, "precision", { x: M + 3.3, y: 4.35, w: 3, h: 0.4, fontSize: 13, color: C.muted });
text(s, "Легальных клиентов в «высоком»: 0 / 4. ИП, фрилансер, сбор на лечение и продавец маркетплейса остаются зелёными.", { x: M + 0.3, y: 4.95, w: 6, h: 0.75, fontSize: 13.5, color: C.text, lineSpacingMultiple: 1.1 });
card(s, M + 6.8, 2.4, W - M - (M + 6.8), 3.4);
text(s, "ЗВОНКИ · словарь без LLM", { x: M + 7.1, y: 2.65, w: 5, h: 0.4, fontFace: "Consolas", fontSize: 12.5, bold: true, color: C.green });
text(s, "3,6%", { x: M + 7.1, y: 3.1, w: 5, h: 1.3, fontFace: HEAD, fontSize: 60, bold: true, color: C.text });
text(s, "ложных тревог на 28 обычных разговорах. Единственное жёлтое — участковый об уголовном деле.", { x: M + 7.1, y: 4.5, w: 5.2, h: 1.2, fontSize: 13.5, color: C.text, lineSpacingMultiple: 1.1 });
text(s, "109 тестов pytest зелёные · e2e 43/43 · граф: precision 0.84, recall 0.96 на синтетической разметке", { x: M, y: 6.1, w: W - 2 * M, h: 0.5, fontSize: 13, color: C.muted });
foot(s, "Синтетическая разметка (детерминированный seed). Числа из вывода python -m app.eval");
s.addNotes("Мы не просто говорим «работает». Денежный след ловит 11 из 11 сценариев при 100% precision, и ни один из четырёх легальных клиентов не попадает в «высокий». По звонкам — 3,6% ложных. Весь код покрыт тестами.");

// ---------- 9. Stack / real vs stub ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Как это сделано");
title(s, "Один движок риска, честная граница демо");
const stack = "Python 3.12 · FastAPI · WebSocket · SQLAlchemy + SQLite · NetworkX + Louvain · RapidFuzz · aiogram 3 (Telegram) · ванильный JS + Tailwind · Docker / Render · PWA";
card(s, M, 2.3, W - 2 * M, 0.95, C.card2);
text(s, stack, { x: M + 0.25, y: 2.3, w: W - 2 * M - 0.5, h: 0.95, fontSize: 13.5, color: C.text, valign: "middle", lineSpacingMultiple: 1.05 });
card(s, M, 3.5, (W - 2 * M - 0.4) / 2, 2.9);
text(s, "Работает по-настоящему", { x: M + 0.25, y: 3.72, w: 5.5, h: 0.4, fontSize: 16, bold: true, color: C.green });
text(s, [
  "Движок риска, пауза и охлаждение переводов",
  "Распознавание речи и LLM (с ключом OpenAI)",
  "Граф дропов: PageRank, Louvain, риск-сети",
  "Fraud DNA: почерк и денежный след",
  "Telegram-бот и Mini App",
].map((t, i, a) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: i < a.length - 1, color: C.text } })), { x: M + 0.25, y: 4.25, w: 5.5, h: 2.1, fontSize: 13.5, paraSpaceAfter: 8 });
const rx = M + (W - 2 * M - 0.4) / 2 + 0.4;
card(s, rx, 3.5, (W - 2 * M - 0.4) / 2, 2.9);
text(s, "Заглушки демо", { x: rx + 0.25, y: 3.72, w: 5.5, h: 0.4, fontSize: 16, bold: true, color: C.warn });
text(s, [
  "События звонка от телефона — кнопки демо",
  "Антифрод-центр — журнал в базе данных",
  "Сигнал оператора «Телеком Антифрод»",
  "Клиенты и переводы — синтетика (seed)",
  "device_id и путь по экранам — упрощённо",
].map((t, i, a) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: i < a.length - 1, color: C.muted } })), { x: rx + 0.25, y: 4.25, w: 5.5, h: 2.1, fontSize: 13.5, paraSpaceAfter: 8 });
s.addNotes("Движок риска, граф, бот, Fraud DNA — работают по-настоящему и покрыты тестами. Честно помечаем, что в демо заглушки: события звонка, Антифрод-центр и сигнал оператора. В проде это даёт сам банк.");

// ---------- 10. Demo + roadmap ----------
s = p.addSlide(); bg(s);
eyebrow(s, "Попробовать и дальше");
title(s, "Живое демо и дорожная карта");
card(s, M, 2.4, 5.2, 4.3);
s.addImage({ path: "static/pitch/qr-demo.png", x: M + 0.45, y: 2.75, w: 2.2, h: 2.2 });
text(s, "Наведите камеру", { x: M + 0.45, y: 5.0, w: 2.2, h: 0.3, fontSize: 12, color: C.muted, align: "center" });
text(s, [
  { text: "bcc-shield.onrender.com", options: { color: C.green, breakLine: true, bold: true } },
  { text: "youtu.be/NZdKt6uT3Gs — видео", options: { color: C.text, breakLine: true } },
  { text: "@BCCshieldbot — бот семьи", options: { color: C.text, breakLine: true } },
  { text: "github.com/RootVandal/BCCShield", options: { color: C.muted } },
], { x: M + 2.95, y: 3.0, w: 2.1, h: 3.3, fontFace: "Consolas", fontSize: 12.5, lineSpacingMultiple: 1.6, valign: "middle" });
card(s, M + 5.6, 2.4, W - M - (M + 5.6), 4.3);
text(s, "Дорожная карта", { x: M + 5.85, y: 2.65, w: 5, h: 0.4, fontSize: 16, bold: true, color: C.text });
text(s, [
  "Интеграция с CallKit / Android и пилотом «Телеком Антифрод»",
  "Реальный обмен с Национальным Антифрод-центром",
  "Согласование подменного экрана приманки с НБРК",
  "Онбординг доверенных лиц в приложении БЦК",
  "Fraud DNA на боевых данных банка",
].map((t, i, a) => ({ text: t, options: { bullet: { indent: 15 }, breakLine: i < a.length - 1, color: C.text } })), { x: M + 5.85, y: 3.25, w: 6.05, h: 3.1, fontSize: 14, paraSpaceAfter: 12, lineSpacingMultiple: 1.05 });
s.addNotes("Демо живое — можно отсканировать QR и пройти сценарии. Дальше: интеграции с телефоном и Антифрод-центром, юридическое согласование приманки, онбординг семьи в приложении банка и Fraud DNA на боевых данных.");

// ---------- 11. Thanks ----------
s = p.addSlide(); bg(s);
logo(s, M, 0.9, 0.85);
text(s, "BCC Shield", { x: M + 1.1, y: 1.0, w: 8, h: 0.7, fontSize: 24, bold: true, color: C.text, valign: "middle" });
text(s, "Спасибо", { x: M, y: 2.9, w: 11, h: 1.6, fontFace: HEAD, fontSize: 88, bold: true, color: C.text });
text(s, "Семья успевает остановить мошенника — ещё до перевода.", { x: M, y: 4.7, w: 10, h: 0.6, fontSize: 22, color: C.muted });
text(s, "Команда <<НАЗВАНИЕ КОМАНДЫ>>", { x: M, y: H - 0.95, w: 7, h: 0.4, fontSize: 15, color: C.muted });
text(s, "bcc-shield.onrender.com  ·  @BCCshieldbot", { x: W - M - 6, y: H - 0.95, w: 6, h: 0.4, fontSize: 14, color: C.green, align: "right", fontFace: "Consolas" });
s.addImage({ path: "static/pitch/qr-demo.png", x: W - M - 1.5, y: 1.0, w: 1.5, h: 1.5 });
s.addNotes("Спасибо. Главная мысль: семья успевает остановить мошенника ещё до перевода. Готовы ответить на вопросы.");

p.writeFile({ fileName: "static/pitch/BCC_Shield_pitch.pptx" }).then((f) => console.log("written", f));
