/* Guestbook on /contact/: threaded comments stored in Supabase; only approved posts are shown. */
(function () {
  var gb = document.getElementById('guestbook');
  if (!gb) return;
  var base = gb.dataset.url.replace(/\/+$/, '') + '/rest/v1/guestbook';
  var key = gb.dataset.key;
  var list = gb.querySelector('.gb-list');
  var MAX_DEPTH = 3;

  function headers(extra) {
    var h = { apikey: key, 'Content-Type': 'application/json' };
    if (key.indexOf('eyJ') === 0) h.Authorization = 'Bearer ' + key;
    for (var k in extra) h[k] = extra[k];
    return h;
  }
  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt != null) n.textContent = txt;
    return n;
  }
  function fmtDate(s) {
    var d = new Date(s);
    return isNaN(d) ? '' : d.getFullYear() + '.' + String(d.getMonth() + 1).padStart(2, '0') + '.' + String(d.getDate()).padStart(2, '0');
  }

  function post(form, parentId) {
    var status = form.querySelector('.gb-status');
    var btn = form.querySelector('button[type=submit]');
    var as = form.elements.as, nameIn = form.elements.name, mailIn = form.elements.email;
    as.addEventListener('change', function () {
      var named = as.value === 'name';
      nameIn.hidden = mailIn.hidden = !named; nameIn.required = named;
      if (named) nameIn.focus();
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.elements.website && form.elements.website.value) return;
      var body = {
        name: as.value === 'name' ? nameIn.value.trim() : 'Anonymous',
        message: form.elements.message.value.trim(),
        parent_id: parentId || null
      };
      var mail = as.value === 'name' ? mailIn.value.trim() : '';
      if (mail) body.email = mail;
      if (!body.name || !body.message) return;
      btn.disabled = true;
      status.textContent = 'Posting…';
      fetch(base, { method: 'POST', headers: headers({ Prefer: 'return=minimal' }), body: JSON.stringify(body) })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.elements.message.value = '';
          status.textContent = 'Thanks! It will appear after review.';
        })
        .catch(function () { status.textContent = 'Could not post. Please try again later.'; })
        .then(function () { btn.disabled = false; });
    });
  }

  function replyForm(parentId) {
    var f = el('form', 'gb-form gb-reply');
    f.innerHTML = '<div class="gb-row"><select name="as"><option value="name">Name</option><option value="anon">Anonymous</option></select><input type="text" name="name" placeholder="Your name" maxlength="40" required><input type="email" name="email" placeholder="Email (not shown)" maxlength="120"></div>' +
      '<textarea name="message" rows="3" placeholder="Reply" maxlength="2000" required></textarea>' +
      '<input type="text" name="website" class="gb-hp" tabindex="-1" autocomplete="off">' +
      '<div class="gb-foot"><button type="submit">Reply</button><button type="button" class="gb-cancel">Cancel</button><span class="gb-status" aria-live="polite"></span></div>';
    post(f, parentId);
    f.querySelector('.gb-cancel').addEventListener('click', function () { f.remove(); });
    return f;
  }

  function render(node, depth) {
    var li = el('li', 'gb-item' + (node.is_owner ? ' gb-owner' : ''));
    var meta = el('div', 'gb-meta');
    meta.appendChild(el('b', '', node.name));
    if (node.is_owner) meta.appendChild(el('span', 'gb-badge', 'author'));
    meta.appendChild(el('span', 'gb-date', fmtDate(node.created_at)));
    li.appendChild(meta);
    li.appendChild(el('p', 'gb-msg', node.message));
    var act = el('button', 'gb-act', 'Reply');
    act.type = 'button';
    act.addEventListener('click', function () {
      var open = li.querySelector(':scope > .gb-reply');
      if (open) { open.remove(); return; }
      var f = replyForm(node.id);
      li.insertBefore(f, li.querySelector(':scope > .gb-children'));
      f.elements.message.focus();
    });
    li.appendChild(act);
    var kids = el('ol', 'gb-children' + (depth >= MAX_DEPTH ? ' gb-flat' : ''));
    node.children.forEach(function (ch) { kids.appendChild(render(ch, depth + 1)); });
    li.appendChild(kids);
    return li;
  }

  post(gb.querySelector('.gb-main'), null);

  fetch(base + '?select=id,created_at,parent_id,name,message,is_owner&order=created_at.asc', { headers: headers({}) })
    .then(function (r) { return r.ok ? r.json() : []; })
    .then(function (rows) {
      var byId = {}, roots = [];
      rows.forEach(function (r) { r.children = []; byId[r.id] = r; });
      rows.forEach(function (r) { (r.parent_id && byId[r.parent_id] ? byId[r.parent_id].children : roots).push(r); });
      roots.reverse().forEach(function (r) { list.appendChild(render(r, 1)); });
    })
    .catch(function () {});
})();
