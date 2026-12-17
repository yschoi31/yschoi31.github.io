/* Count one visit per browser tab session, on whichever page it starts (FeedPulse pixel; no cookies).
   Not counted: moving between pages in the same tab, the site owner's own browser (open any page once
   with ?me=1; ?me=0 undoes it), and automated browsers. */
(function () {
  var s = document.currentScript, id = s && s.dataset.site;
  if (!id || /^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
  function store(kind) { try { return window[kind]; } catch (e) { return null; } }
  var local = store('localStorage'), session = store('sessionStorage');
  var me = /[?&]me=([01])\b/.exec(location.search);
  if (me && local) {
    if (me[1] === '1') local.setItem('vt-me', '1'); else local.removeItem('vt-me');
  }
  if (local && local.getItem('vt-me') === '1') return;
  if (navigator.webdriver) return;
  if (session) {
    if (session.getItem('vt-on')) return;
    session.setItem('vt-on', '1');
  }
  var send = function () {
    var i = new Image();
    i.src = 'https://feed-pulse.com/api/track-pixel/' + id +
      '?path=' + encodeURIComponent(location.pathname || '/') +
      '&title=' + encodeURIComponent((document.title || '').slice(0, 160)) +
      '&host=' + encodeURIComponent(location.host) +
      '&ref=' + encodeURIComponent(document.referrer || '');
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', send, { once: true });
  else setTimeout(send, 80);
})();
