/* Contact page: message form (Google Form backend, mailto fallback) and approved discussion list (published Google Sheet CSV). */
(function () {
  var form = document.getElementById('ct-form');
  if (form) {
    var status = form.querySelector('.ct-status');
    var btn = form.querySelector('button');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var d = form.dataset;
      var name = form.elements.name.value.trim();
      var email = form.elements.email.value.trim();
      var msg = form.elements.message.value.trim();
      if (!name || !msg) return;
      if (!d.action) {
        var body = msg + '\n\n- ' + name + (email ? ' (' + email + ')' : '');
        location.href = 'mailto:' + d.mailto + '?subject=' + encodeURIComponent('Message from ' + name) + '&body=' + encodeURIComponent(body);
        return;
      }
      var fd = new FormData();
      fd.append(d.fName, name);
      if (d.fEmail) fd.append(d.fEmail, email);
      fd.append(d.fMessage, msg);
      btn.disabled = true;
      status.textContent = 'Sending…';
      fetch(d.action, { method: 'POST', mode: 'no-cors', body: fd })
        .then(function () { form.reset(); status.textContent = 'Sent. Thank you!'; })
        .catch(function () { status.textContent = 'Could not send. Please email me instead.'; })
        .then(function () { btn.disabled = false; });
    });
  }

  var thread = document.getElementById('ct-thread');
  if (!thread || !thread.dataset.csv) return;

  function parseCSV(text) {
    var rows = [], row = [], cell = '', q = false;
    for (var i = 0; i < text.length; i++) {
      var ch = text[i];
      if (q) {
        if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; }
        else cell += ch;
      } else if (ch === '"') q = true;
      else if (ch === ',') { row.push(cell); cell = ''; }
      else if (ch === '\n' || ch === '\r') {
        if (ch === '\r' && text[i + 1] === '\n') i++;
        row.push(cell); rows.push(row); row = []; cell = '';
      } else cell += ch;
    }
    if (cell || row.length) { row.push(cell); rows.push(row); }
    return rows;
  }
  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt) n.textContent = txt;
    return n;
  }

  fetch(thread.dataset.csv)
    .then(function (r) { return r.text(); })
    .then(function (t) {
      var rows = parseCSV(t).slice(1).filter(function (r) { return r[2] && r[2].trim(); });
      if (!rows.length) return;
      var list = thread.querySelector('.ct-list');
      rows.reverse().forEach(function (r) {
        var li = el('li', 'ct-item');
        var meta = el('div', 'ct-meta');
        meta.appendChild(el('b', '', r[1] || 'Anonymous'));
        if (r[0]) meta.appendChild(el('span', '', String(r[0]).split(' ')[0]));
        li.appendChild(meta);
        li.appendChild(el('p', 'ct-q', r[2]));
        if (r[3] && r[3].trim()) {
          var a = el('div', 'ct-a');
          a.appendChild(el('b', '', 'Yuseon'));
          a.appendChild(el('p', '', r[3]));
          li.appendChild(a);
        }
        list.appendChild(li);
      });
      thread.hidden = false;
    })
    .catch(function () {});
})();
