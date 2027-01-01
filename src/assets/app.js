{
  // Everything is already in the HTML; this refreshes what depends on today's date.
  const DAY = 864e5, $ = (s, r = document) => r.querySelector(s), all = (s) => [...document.querySelectorAll(s)];
  const root = document.body.dataset.root;
  const k = new Date(Date.now() + 9 * 36e5); // Korean date, read with getUTC*
  const fake = new URLSearchParams(location.search).get("date"); // ?date=2027-01-20 to preview a day
  const t = fake && !isNaN(Date.parse(fake)) ? new Date(fake) : k;
  // Days from 1 January in a year without 29 February, like the numbers in season.json.
  const now = Math.round((Date.UTC(2026, t.getUTCMonth(), t.getUTCMonth() === 1 ? Math.min(28, t.getUTCDate()) : t.getUTCDate()) - Date.UTC(2026, 0, 1)) / DAY);
  const date = (d) => { const x = new Date(Date.UTC(2026, 0, 1) + d * DAY); return `${x.getUTCMonth() + 1}월\u00a0${x.getUTCDate()}일`; };
  const span = (d) => d < 10 ? `${d}일` : `${Math.round(d / 7)}주`;
  const state = (s, e) => {
    for (const n of [now, now + 365]) if (s <= n && n < e) return { on: true, days: e - n, gone: (n - s) / (e - s) };
    return { on: false, days: (s - now + 365) % 365, gone: 0 };
  };

  for (const el of all("[data-s]")) {
    const s = state(+el.dataset.s, +el.dataset.e);
    el.textContent = s.on ? `${span(s.days)}쯤 남음` : `${date(+el.dataset.s)}쯤 시작`;
    el.classList.toggle("in", s.on);
    el.state = s;
  }
  for (const el of all("[data-when]")) el.hidden = !state(...el.dataset.when.split(",").map(Number)).on;
  const area = $("[data-area-pick]");
  if (area) {
    const aim = () => { for (const a of all("[data-map]")) a.href = "https://map.naver.com/p/search/" + encodeURIComponent(`${area.value} ${a.dataset.map}`.trim()); };
    area.addEventListener("change", aim);
    aim(); // the browser may keep the choice after going back
  }
  const old = $("[data-stale]"); // the ranking is made every morning; say so when that has failed for days
  if (old && (k - new Date(old.dataset.stale)) / DAY > 4) {
    const [, m, d] = old.dataset.stale.split("-");
    old.textContent = `며칠째 새 순위를 받지 못했어요. ${+m}월 ${+d}일까지의 결과입니다.`;
    old.hidden = false;
  }
  const ending = $(".ending"); // the four seasons that end first
  if (ending) {
    const cards = [...ending.children], st = (c) => $("em", c).state;
    cards.sort((a, b) => st(b).on - st(a).on || st(a).days - st(b).days).forEach((c) => ending.append(c));
    const some = st(cards[0]).on;
    cards.forEach((c, n) => { c.hidden = n > 3 || (some && !st(c).on); });
    $("[data-ending]").textContent = some ? "곧 끝나는 디저트와 파는 동네" : "곧 시작하는 디저트";
  }
  const rows = all(".row"), times = all("[data-time]");
  if (rows.length) {
    const st = (r) => $("em", r).state;
    rows.sort((a, b) => st(b).on - st(a).on || st(a).days - st(b).days).forEach((r) => r.parentNode.append(r));
    const show = (time) => {
      for (const c of times) c.setAttribute("aria-pressed", c.dataset.time === time);
      for (const r of rows) r.hidden = !(time === "전체" || (time === "지금 철" ? st(r).on || r === rows[0] : r.dataset.t === time));
    };
    for (const c of times) c.addEventListener("click", () => show(c.dataset.time));
    show("지금 철");
  }

  for (const box of all(".cal, .chart"))
    for (const line of box.querySelectorAll(".mini .now, .plot .now")) line.style.left = (now - box.dataset.zero + 365) % 365 / 3.65 + "%";
  const chart = $(".chart");
  if (chart) { // the value under the pointer, or under the arrow keys
    const plot = $(".plot", chart), tip = $(".tip", chart), days = JSON.parse(chart.dataset.days), zero = +chart.dataset.zero, first = chart.dataset.from; // with data-from: one value per week
    const last = first ? days.length - 1 : 364, at = (i) => first ? i : (i + zero) % 365;
    const label = (i) => { if (!first) return date(at(i)); const d = new Date(Date.parse(first) + i * 7 * DAY); return `${d.getUTCFullYear()}년 ${d.getUTCMonth() + 1}월\u00a0${d.getUTCDate()}일 주`; };
    let x = first ? days.indexOf(100) : (days.indexOf(100) - zero + 365) % 365;
    const show = (to) => {
      x = Math.max(0, Math.min(last, to));
      const d = at(x);
      tip.hidden = false;
      tip.style.left = 100 * x / (first ? last : 365) + "%";
      tip.style.setProperty("--y", 100 - days[d] + "%");
      tip.className = "tip" + (x > last * .68 ? " left" : "");
      tip.innerHTML = `<span><b>${days[d] || "1 미만"}</b>${label(x)}</span>`;
    };
    const hide = () => { tip.hidden = true; };
    const point = (ev) => { const b = plot.getBoundingClientRect(); show(Math.round((ev.clientX - b.left) / b.width * (first ? last : 365))); };
    plot.addEventListener("pointermove", point);
    plot.addEventListener("pointerdown", point);
    plot.addEventListener("pointerleave", (ev) => { if (ev.pointerType === "mouse") hide(); });
    plot.addEventListener("focus", () => { if (plot.matches(":focus-visible")) show(x); });
    plot.addEventListener("blur", hide);
    plot.addEventListener("keydown", (ev) => {
      const step = { ArrowLeft: -1, ArrowRight: 1 }[ev.key];
      if (step) { ev.preventDefault(); show(x + step * (ev.shiftKey ? 7 : 1)); }
    });
  }

  if (window.SEASON) {
    const on = (k) => state(SEASON[k][1], SEASON[k][2]), keys = Object.keys(SEASON);
    const ripe = keys.filter((k) => on(k).on);
    if (!ripe.length) ripe.push(keys.sort((a, b) => on(a).days - on(b).days)[0]);
    $("[data-season]").textContent = ["겨울", "봄", "여름", "가을"][Math.floor((t.getUTCMonth() + 1) % 12 / 3)];
    const picture = (key) => `${root}assets/px/${key}.png`;
    const words = (key) => {
      const [name, start, end, shops] = SEASON[key], s = on(key);
      $("[data-title]").textContent = s.on ? `${name}\n이번 철은 ${span(s.days)}쯤 남았어요` : `${name}\n${date(start)}쯤 시작해요`;
      $("[data-sub]").textContent = `최근 다섯 번의 철에 ${name} 검색은 보통 ${date(end)}쯤 정점의 절반으로 줄었어요.`
        + (shops ? ` AI 답변에서는 가게 ${shops}곳에 이 메뉴가 나왔어요.` : "");
    };
    const draw = (key) => {
      words(key);
      const [name, start, end] = SEASON[key], { gone, on: open } = on(key);
      $("[data-food]").src = picture(key);
      const pen = $(".clock canvas").getContext("2d"), turn = 2 * Math.PI * gone, dx = Math.sin(turn), dy = -Math.cos(turn);
      pen.clearRect(0, 0, 136, 136);
      for (let y = 0; y < 136; y++) for (let x = 0; x < 136; x++) { // square pixels, like the drawings
        const a = x - 67.5, b = y - 67.5, far = Math.hypot(a, b), along = a * dx + b * dy, off = Math.abs(a * dy - b * dx);
        const hand = open && along > 0 && along < 46 && off < (along > 36 ? (46 - along) * .6 : 1.6);
        if (hand) pen.fillStyle = "#3b0b14";
        else if (far >= 39 && far < 44) pen.fillStyle = (Math.atan2(a, -b) + 2 * Math.PI) % (2 * Math.PI) < turn ? "#ecd9d6" : "#c8102e";
        else continue;
        pen.fillRect(x, y, 1, 1);
      }
      const tag = $(".today");
      tag.hidden = !open;
      tag.style.left = 50 + 55 * dx + "%"; tag.style.top = 50 + 55 * dy + "%";
      $(".clock").setAttribute("aria-label", `${name}: ${date(start)}부터 ${date(end)}까지를 12시간으로 보면 오늘은 ${Math.floor(12 * gone) || 12}시쯤입니다.`);
      $("[data-from]").firstChild.data = date(start); $("[data-to]").firstChild.data = date(end);
    };

    // Random order; everything in season is shown once before anything comes back.
    let queue = [], current;
    const next = () => {
      if (!queue.length) {
        queue = [...ripe];
        for (let i = queue.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [queue[i], queue[j]] = [queue[j], queue[i]]; }
        if (queue[0] === current) queue.push(queue.shift());
      }
      return queue.shift();
    };
    const box = $(".say [data-fade]"), parts = all("[data-fade]");
    const fit = () => { // room for the longest text, so the form below does not jump
      box.style.minHeight = "";
      box.style.minHeight = Math.max(...ripe.map((k) => { words(k); return box.offsetHeight; })) + "px";
      words(current);
    };
    draw(current = next());
    fit();
    document.fonts?.ready.then(fit);
    addEventListener("resize", fit);

    if (ripe.length > 1 && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      const FADE = 1800, STAY = 6000, rest = (ms) => new Promise((r) => setTimeout(r, ms));
      (async () => {
        for (;;) {
          await rest(STAY);
          const key = next(), img = new Image();
          img.src = picture(key);
          for (const p of parts) p.classList.add("gone");
          await Promise.all([rest(FADE), img.decode().catch(() => {})]);
          draw(current = key);
          for (const p of parts) p.classList.remove("gone");
          await rest(FADE);
        }
      })();
    }
  }

  const lifts = $(".lifts"); // this season first, also when the page was built in another one
  if (lifts) {
    const names = ["겨울", "봄", "여름", "가을"], current = Math.floor((t.getUTCMonth() + 1) % 12 / 3);
    for (const el of all(".lifts h3 small")) el.remove();
    for (let n = 0; n < 4; n++) lifts.append($(`[data-lift="${names[(current + n) % 4]}"]`));
    const tag = document.createElement("small"); tag.textContent = "지금"; $("h3", lifts).append(tag);
  }

  const pop = $("[data-pop]");
  if (pop?.showModal) {
    const body = $("[data-pop-body]"), make = (tag, text, cls) => { const el = document.createElement(tag); if (text) el.textContent = text; if (cls) el.className = cls; return el; };
    const title = (text) => { const h = make("h3", text); h.id = "pop-title"; h.tabIndex = -1; return h; };
    const place = (area, [slug, label, n, top, some]) => { // one neighbourhood
      const tags = make("p", "", "tags"), list = make("ul", "", "some"), link = make("a", `가게 ${n}곳 모두 보기`, "btn");
      for (const [name, count] of top) { const s = make("span", name + " "); s.append(make("small", count)); tags.append(s); }
      for (const [name, menu] of some) { const li = make("li"); li.append(make("b", name), make("small", menu)); list.append(li); }
      link.href = `${root}region/${slug}/`;
      body.replaceChildren(title(`${label} 디저트 가게 ${n}곳`), make("p", "많이 나온 메뉴"), tags, make("p", "이런 가게가 있어요"), list, link);
      if (AREAS[area].length > 1) {
        const back = make("button", `${area} 동네 다시 고르기`, "link");
        back.type = "button"; back.addEventListener("click", () => { open(area); $("#pop-title").focus(); });
        body.prepend(back);
      }
    };
    const open = (area) => {
      const regions = AREAS[area];
      if (regions.length === 1) return place(area, regions[0]);
      const box = make("div", "", "choose");
      for (const r of [...regions].sort((a, b) => b[2] - a[2])) {
        const b = make("button", r[1], "c" + (1 + [8, 12, 16, 20].filter((s) => r[2] > s).length));
        b.type = "button"; b.append(make("small", r[2]));
        b.addEventListener("click", () => { place(area, r); $("#pop-title").focus(); });
        box.append(b);
      }
      body.replaceChildren(title(`${area} 디저트 가게 ${regions.reduce((n, r) => n + r[2], 0)}곳`), make("p", "동네를 골라 주세요. 가게가 많을수록 진합니다."), box);
    };
    for (const el of all(".map [data-area]")) {
      const area = el.dataset.area, same = all(`.map [data-area="${area}"]`);
      el.addEventListener("click", (ev) => { ev.preventDefault(); open(area); pop.showModal(); pop.scrollTop = 0; });
      for (const [type, on] of [["pointerenter", true], ["pointerleave", false], ["focus", true], ["blur", false]])
        el.addEventListener(type, () => { for (const s of same) s.classList.toggle("hot", on); });
    }
    $("[data-close]").addEventListener("click", () => pop.close());
    pop.addEventListener("click", (ev) => { if (ev.target === pop) pop.close(); }); // outside the window
  }

  const form = $("[data-pick]");
  if (form) {
    const msg = $("[data-msg]", form), go = (slug) => { location.href = `${root}region/${slug}/`; };
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      if ($("select", form).value) go($("select", form).value);
      else { msg.textContent = "동네를 먼저 골라 주세요."; $("select", form).focus(); }
    });

    // Chrome 144+ draws <geolocation> as its own button: it opens the permission dialog, even after an earlier "block".
    // Other browsers show the plain button inside it, which opens their usual dialog.
    const geo = $("[data-geo]", form), fix = $("[data-fix]", form), own = typeof HTMLGeolocationElement === "function";
    const pick = " 위에서 동네를 직접 골라도 됩니다.";
    // Some browsers (those inside other apps, or after an earlier "block") refuse without ever showing a dialog.
    const refused = "이 브라우저가 위치를 막고 있어요. 허용 창이 안 뜨면 이 주소를 Chrome이나 Edge에서 열어 주세요.";
    let waiting = false;
    const arrived = ({ coords: c }) => {
      waiting = false; fix.hidden = true;
      const far = ([a, b]) => Math.hypot(a - c.latitude, (b - c.longitude) * Math.cos(c.latitude * Math.PI / 180)) * 111;
      const [slug, point] = Object.entries(POINTS).sort((a, b) => far(a[1]) - far(b[1]))[0];
      if (far(point) > 300) { msg.textContent = "지금 계신 곳 가까이에는 자료가 있는 동네가 없어요." + pick; return; }
      msg.textContent = `가장 가까운 ${$(`option[value="${slug}"]`, form).textContent} 가게로 이동합니다.`;
      go(slug);
    };
    const failed = async (error) => {
      const site = await navigator.permissions?.query({ name: "geolocation" }).catch(() => null);
      if (site?.state === "denied") { fix.hidden = true; msg.textContent = refused + pick; return; } // not a matter of Windows settings
      const windows = /Windows/.test(navigator.userAgent);
      fix.hidden = error.code === 3 || !windows;
      msg.textContent = error.code === 3 ? "위치를 찾는 데 너무 오래 걸려요. 다시 눌러 보세요." + pick
        : (windows ? "위치를 받지 못했어요. 아래 버튼으로 윈도우 위치를 켜고 돌아오면 다시 찾습니다."
          : "위치를 받지 못했어요. 기기의 위치가 켜져 있는지 확인해 주세요.")
          + pick;
    };
    const ask = () => {
      if (!navigator.geolocation) { msg.textContent = "이 브라우저에서는 위치를 쓸 수 없어요." + pick; return; }
      msg.textContent = "위치를 확인하고 있어요.";
      navigator.geolocation.getCurrentPosition(arrived, failed, { timeout: 15000, maximumAge: 6e5 });
    };
    geo.addEventListener("location", () => geo.position ? arrived(geo.position) : geo.error && failed(geo.error));
    if (own) { // the dialog belongs to the browser; say what to do in case it does not appear
      const hint = () => {
        if (geo.permissionStatus === "granted") { msg.textContent = "위치를 확인하고 있어요."; return; }
        if (geo.permissionStatus === "denied") { fix.hidden = true; msg.textContent = refused + pick; return; }
        fix.hidden = !/Windows/.test(navigator.userAgent);
        msg.textContent = "허용 창이 뜨면 허용을 눌러 주세요." + (fix.hidden ? "" : " 창이 안 뜨면 아래에서 윈도우 위치를 켜 주세요.");
      };
      geo.addEventListener("click", hint);
      geo.addEventListener("promptdismiss", () => { msg.textContent = (geo.permissionStatus === "denied" ? refused : "위치를 허용하지 않았어요.") + pick; fix.hidden = true; });
    }
    $("[data-near]", form).addEventListener("click", ask);
    $("a", fix).addEventListener("click", () => { waiting = true; });
    addEventListener("focus", () => { if (waiting) ask(); }); // back from Windows settings
  }

  const chips = all("[data-f]");
  const more = $("[data-more]"), openChips = () => { for (const c of chips) c.hidden = false; if (more) more.hidden = true; };
  if (more) more.addEventListener("click", () => { openChips(); chips.find((c) => c.getAttribute("aria-pressed") === "true").focus(); });
  const filter = (key) => {
    if (chips.some((c) => c.hidden && c.dataset.f === key)) openChips();
    for (const c of chips) c.setAttribute("aria-pressed", c.dataset.f === key);
    for (const s of all(".shop")) s.hidden = key !== "" && !s.dataset.k.split(" ").includes(key);
  };
  for (const c of chips) c.addEventListener("click", () => { filter(c.dataset.f); history.replaceState(null, "", c.dataset.f ? "#" + c.dataset.f : location.pathname); });
  const wanted = location.hash.slice(1);
  if (chips.some((c) => c.dataset.f && c.dataset.f === wanted)) filter(wanted);

  const share = $("[data-share]");
  if (share) share.addEventListener("click", async () => {
    const msg = share.nextElementSibling;
    try {
      if (navigator.share) await navigator.share({ title: document.title, url: location.href });
      else { await navigator.clipboard.writeText(location.href); msg.textContent = "주소를 복사했어요."; }
    } catch (err) { if (err.name !== "AbortError") msg.textContent = "공유하지 못했어요. 주소창의 주소를 복사해 주세요."; }
  });
}
