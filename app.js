(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var FREE = /^(gmail|yahoo|hotmail|outlook|rediffmail|proton)\./i;
  var SAMPLES = {
    scam: { ad: "URGENT HIRING! Work from home and earn 50,000 per week. No experience needed, guaranteed income. Pay a refundable registration fee of 1,500 to confirm your interview slot. Limited seats, apply now. Send your Aadhaar and bank account details on WhatsApp. Contact: hr.globaltech@gmail.com", co: "Global Tech Solutions", site: "globaltechsolutions.com", mail: "" },
    real: { ad: "Junior Software Engineer, Chennai. We are looking for a graduate with knowledge of Python and SQL. Responsibilities include building internal tools and writing tests. Apply through the careers page on our website. Shortlisted candidates will be invited to two interview rounds. We never charge applicants any fee.", co: "Acme Software", site: "acmesoftware.com", mail: "careers@acmesoftware.com" }
  };
  var RULES = [
    { id: "fee", w: 35, sev: "hi", title: "Asks for money", why: "Genuine employers do not charge to apply, train or interview.", re: /(registration|training|interview|security|processing|application|kit|joining)\s*(fee|charge|payment|amount)|refundable|pay\s+(a\s+|an\s+)?(fee|deposit|amount)|send\s+money|\bdeposit\b/gi },
    { id: "pii", w: 30, sev: "hi", title: "Asks for sensitive data", why: "ID numbers and bank details should only be shared after a verified hire.", re: /aadhaar|aadhar|passport|bank\s+(account|details)|card\s+number|password|\botp\b|\bssn\b|pan\s+card/gi },
    { id: "claim", w: 25, sev: "md", title: "Unrealistic promises", why: "Very high pay, guaranteed income or no skills needed is a common lure.", re: /guarantee[d]?\s+(income|job|salary|placement)|no\s+(experience|skills?|qualification)\s+(needed|required)|easy\s+money|100%\s*(job|placement|guarantee)|earn\s+[^.]{0,25}\b(per|a)\s*(day|week)/gi },
    { id: "rush", w: 15, sev: "md", title: "Pressure and urgency", why: "Rushing you leaves less time to check the offer.", re: /\burgent(ly)?\b|immediately|limited\s+(seats|slots|vacancies)|apply\s+now|today\s+only|\bhurry\b|last\s+chance|within\s+24\s*hours/gi },
    { id: "chat", w: 15, sev: "md", title: "Chat-app contact", why: "Official recruiters usually use company email or a careers portal.", re: /whatsapp|telegram|dm\s+me/gi }
  ];

  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function domain(s) { return (s || "").trim().toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").split(/[\/?#]/)[0]; }

  function analyse(text, site, mail, co) {
    var score = 0, reasons = [], ranges = [], notes = [];
    RULES.forEach(function (r) {
      var m, found = false; r.re.lastIndex = 0;
      while ((m = r.re.exec(text)) !== null) { found = true; ranges.push([m.index, m.index + m[0].length]); if (m[0].length === 0) r.re.lastIndex++; }
      if (found) { score += r.w; reasons.push({ sev: r.sev, title: r.title, why: r.why }); }
    });
    var emailRe = /[\w.+-]+@([\w-]+(?:\.[\w-]+)+)/g, m, textMail = null;
    while ((m = emailRe.exec(text)) !== null) { ranges.push([m.index, m.index + m[0].length]); if (!textMail) textMail = m[1].toLowerCase(); }
    var md = mail && mail.indexOf("@") > 0 ? mail.split("@")[1].toLowerCase() : textMail;
    var sd = domain(site);
    if (md && FREE.test(md)) {
      if (co || sd) { score += 15; reasons.push({ sev: "md", title: "Free email used for a company", why: "The contact uses a free email service while naming a company. Weak signal alone, since some small businesses do this." }); }
      else { score += 8; reasons.push({ sev: "lo", title: "Free email address", why: "Weak signal. Check who owns the address." }); }
    } else if (md && sd) {
      if (md === sd || md.slice(-(sd.length + 1)) === "." + sd) notes.push("The email domain matches the website you entered. That is consistent, but not proof.");
      else { score += 25; reasons.push({ sev: "hi", title: "Email does not match the website", why: "The email domain (" + md + ") differs from the company website (" + sd + ")." }); }
    }
    if (!md || !sd) notes.push("Domain consistency was not checked: " + (!sd && !md ? "no website or email was available." : !sd ? "no website was entered." : "no email was available."));
    notes.push("Company registration and domain age were not verified.");
    score = Math.min(score, 100);
    return { score: score, level: score >= 50 ? "high" : score >= 25 ? "med" : "low", reasons: reasons, ranges: ranges, notes: notes, text: text };
  }

  function highlight(text, ranges) {
    ranges.sort(function (a, b) { return a[0] - b[0]; });
    var out = "", pos = 0;
    ranges.forEach(function (r) {
      if (r[0] < pos) { if (r[1] > pos) { out += "<mark>" + esc(text.slice(pos, r[1])) + "</mark>"; pos = r[1]; } return; }
      out += esc(text.slice(pos, r[0])) + "<mark>" + esc(text.slice(r[0], r[1])) + "</mark>"; pos = r[1];
    });
    return out + esc(text.slice(pos));
  }

  var last = null, C = 2 * Math.PI * 46;
  function render(r) {
    var label = { low: "Low risk indicated", med: "Medium risk: verify first", high: "High risk: do not pay or share details" }[r.level];
    var mode = r.ml && r.ml.available ? "Score out of 100. Model estimate: " + Math.round(r.ml.probability * 100) + "% fraud-like wording (TF-IDF + Logistic Regression), combined with warning rules." : "Score out of 100 from warning rules only. The trained model is not connected.";
    var h = '<div class="res ' + r.level + '"><div class="rhead"><div class="gauge" role="img" aria-label="Risk score ' + r.score + ' out of 100"><svg width="104" height="104" viewBox="0 0 104 104"><circle class="bg" cx="52" cy="52" r="46"/><circle class="fg" id="fg" cx="52" cy="52" r="46" stroke-dasharray="' + C + '" stroke-dashoffset="' + C + '"/></svg><b>' + r.score + '</b></div><div><span class="badge">' + label + '</span><p class="note" style="margin:6px 0 0">' + esc(mode) + '</p></div></div>';
    if (r.reasons.length) {
      h += '<h3>Why</h3><ul class="reasons">';
      r.reasons.forEach(function (x) { h += '<li class="s-' + x.sev + '"><b>' + esc(x.title) + '</b><small>' + esc(x.why) + '</small></li>'; });
      h += "</ul>";
    } else h += "<p>No warning signs matched. That does not make the offer safe.</p>";
    if (r.ranges.length) h += '<h3>Flagged text</h3><div class="hl">' + highlight(r.text, r.ranges) + "</div>";
    h += '<h3>Do this next</h3><ul class="next"><li>Find the vacancy on the company’s official website.</li><li>Never pay to apply, train or interview.</li><li>Share ID or bank details only after a verified hire.</li></ul>';
    h += '<p class="note" style="margin-top:10px">' + esc(r.notes.join(" ")) + '</p><button class="ghost" id="save" type="button">Save a report on this device</button></div>';
    $("out").innerHTML = h; last = r;
    requestAnimationFrame(function () { requestAnimationFrame(function () { var fg = $("fg"); if (fg) fg.style.strokeDashoffset = C * (1 - r.score / 100); }); });
    if (window.matchMedia("(max-width:899px)").matches) $("out").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function reports() { try { return JSON.parse(localStorage.getItem("jg_reports") || "[]"); } catch (e) { return mem; } }
  var mem = [];
  function store(a) { mem = a; try { localStorage.setItem("jg_reports", JSON.stringify(a)); } catch (e) {} }
  function list() {
    var a = reports(), ul = $("rlist");
    ul.innerHTML = a.length ? "" : '<li class="note">No reports saved yet.</li>';
    a.forEach(function (x, i) {
      var li = document.createElement("li");
      li.innerHTML = '<span class="badge" style="background:var(--bg)">' + esc(x.level) + '</span><span class="t">' + esc(x.snippet) + '</span><span class="note">' + esc(x.at.slice(0, 10)) + '</span><button class="ghost" data-i="' + i + '" type="button">Delete</button>';
      ul.appendChild(li);
    });
    $("export").disabled = $("wipe").disabled = !a.length;
  }

  function remote(a) {
    var base = (window.JOBGUARD_API || "").replace(/\/$/, ""), ctl = new AbortController();
    var to = setTimeout(function () { ctl.abort(); }, 8000);
    return fetch(base + "/api/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, signal: ctl.signal,
      body: JSON.stringify({ text: a[0], site: a[1], email: a[2], company: a[3] }) })
      .then(function (res) { if (!res.ok) throw 0; return res.json(); })
      .then(function (j) { j.text = a[0]; return j; })
      .catch(function () { return null; })
      .then(function (r) { clearTimeout(to); return r; });
  }
  $("form").addEventListener("submit", function (e) {
    e.preventDefault();
    var t = $("ad").value.trim();
    $("err").hidden = !!t; if (!t) { $("ad").focus(); return; }
    var a = [t, $("site").value, $("mail").value.trim(), $("co").value.trim()];
    var btn = $("form").querySelector(".primary"); btn.disabled = true; btn.textContent = "Analysing…";
    remote(a).then(function (r) { render(r || analyse(a[0], a[1], a[2], a[3])); })
      .then(function () { btn.disabled = false; btn.textContent = "Analyse advertisement"; });
  });
  $("ad").addEventListener("input", function () { $("count").textContent = this.value.length + " characters"; $("err").hidden = true; });
  $("ad").addEventListener("keydown", function (e) { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") $("form").requestSubmit(); });
  document.querySelectorAll("[data-sample]").forEach(function (b) {
    b.addEventListener("click", function () {
      var s = SAMPLES[b.dataset.sample];
      $("ad").value = s.ad; $("co").value = s.co; $("site").value = s.site; $("mail").value = s.mail;
      $("count").textContent = s.ad.length + " characters"; $("form").requestSubmit();
    });
  });
  $("clear").addEventListener("click", function () {
    ["ad", "co", "site", "mail"].forEach(function (i) { $(i).value = ""; });
    $("count").textContent = "0 characters"; $("err").hidden = true; last = null;
    $("out").innerHTML = '<div class="empty"><div class="shield">🛡️</div><h2>Your result appears here</h2><p>Paste an ad and select Analyse, or try one of the examples.</p></div>';
  });
  $("out").addEventListener("click", function (e) {
    if (e.target.id !== "save" || !last) return;
    var a = reports(); a.unshift({ level: last.level, snippet: last.text.slice(0, 80), at: new Date().toISOString() }); store(a);
    try { fetch((window.JOBGUARD_API || "").replace(/\/$/, "") + "/api/report", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ level: last.level, snippet: last.text.slice(0, 80) }) }).catch(function () {}); } catch (x) {}
    e.target.textContent = "Report saved"; e.target.disabled = true; list();
  });
  $("rlist").addEventListener("click", function (e) {
    var i = e.target.getAttribute("data-i"); if (i === null) return;
    var a = reports(); a.splice(+i, 1); store(a); list();
  });
  $("wipe").addEventListener("click", function () { if (confirm("Delete all saved reports on this device?")) { store([]); list(); } });
  $("export").addEventListener("click", function () {
    var url = URL.createObjectURL(new Blob([JSON.stringify(reports(), null, 2)], { type: "application/json" }));
    var a = document.createElement("a"); a.href = url; a.download = "jobguard-reports.json"; a.click(); URL.revokeObjectURL(url);
  });
  $("theme").addEventListener("click", function () {
    var root = document.documentElement, dark = root.getAttribute("data-theme") === "dark" || (!root.getAttribute("data-theme") && matchMedia("(prefers-color-scheme:dark)").matches);
    var next = dark ? "light" : "dark"; root.setAttribute("data-theme", next);
    try { localStorage.setItem("jg_theme", next); } catch (e) {}
  });
  list();
})();
