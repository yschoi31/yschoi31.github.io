/* /contact/manage/: review one guestbook post from the email link (id + HMAC token). */
(function () {
  var root = document.getElementById('gbm');
  if (!root) return;
  var m = document.createElement('meta');
  m.name = 'robots'; m.content = 'noindex';
  document.head.appendChild(m);

  var q = new URLSearchParams(location.search);
  var id = Number(q.get('id')), t = q.get('t') || '';
  var fn = root.dataset.fn;
  var status = root.querySelector('.gbm-status');
  var body = root.querySelector('.gbm-body');
  var result = root.querySelector('.gbm-result');
  var textarea = root.querySelector('textarea');
  var row = null;

  function call(action, extra) {
    var payload = { action: action, id: id, t: t };
    for (var k in extra) payload[k] = extra[k];
    return fetch(fn, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || r.status); return j; }); });
  }
  function fmt(s) { var d = new Date(s); return isNaN(d) ? '' : d.toLocaleString(); }
  function set(sel, txt) { root.querySelector(sel).textContent = txt || ''; }

  function load() {
    call('get').then(function (j) {
      row = j.row;
      status.hidden = true; body.hidden = false;
      set('.gbm-name', row.name);
      set('.gbm-email', row.email || '');
      set('.gbm-date', fmt(row.created_at));
      set('.gbm-state', row.approved ? 'public' : 'pending');
      root.querySelector('.gbm-state').className = 'gbm-state ' + (row.approved ? 'on' : 'off');
      set('.gbm-msg', row.message);
      var p = root.querySelector('.gbm-parent');
      p.textContent = j.parent ? 'In reply to ' + j.parent.name + ': ' + j.parent.message : '';
      p.hidden = !j.parent;
      var rep = root.querySelector('.gbm-replies');
      rep.innerHTML = '';
      j.replies.forEach(function (r) {
        var d = document.createElement('div');
        d.className = 'gbm-reply';
        d.textContent = (r.is_owner ? '↳ You' : '↳ ' + r.name) + (r.approved ? '' : ' (pending)') + ': ' + r.message;
        rep.appendChild(d);
      });
      root.querySelector('[data-act=mail]').disabled = !row.email;
    }).catch(function (e) {
      status.textContent = e.message === 'unauthorized' ? 'This link is invalid.' : e.message === 'not found' ? 'This post no longer exists.' : 'Could not load (' + e.message + ').';
    });
  }

  root.querySelectorAll('[data-act]').forEach(function (b) {
    b.addEventListener('click', function () {
      var act = b.dataset.act, msg = textarea.value.trim();
      if (act === 'mail') {
        location.href = 'mailto:' + row.email + '?subject=' + encodeURIComponent('Re: your comment on yschoi31.github.io') +
          '&body=' + encodeURIComponent((msg ? msg + '\n\n' : '') + '> ' + row.message.replace(/\n/g, '\n> '));
        return;
      }
      if (act === 'reply' && !msg) { result.textContent = 'Write a reply first.'; textarea.focus(); return; }
      if (act === 'delete' && !confirm('Delete this post and its replies?')) return;
      result.textContent = 'Working…';
      call(act, act === 'reply' ? { message: msg } : {}).then(function () {
        if (act === 'delete') { body.hidden = true; status.hidden = false; status.textContent = 'Deleted.'; return; }
        textarea.value = '';
        result.textContent = act === 'reply' ? 'Published with your reply.' : 'Published.';
        load();
      }).catch(function (e) { result.textContent = 'Failed (' + e.message + ').'; });
    });
  });

  if (!id || !t) { status.textContent = 'This link is invalid.'; return; }
  load();
})();
