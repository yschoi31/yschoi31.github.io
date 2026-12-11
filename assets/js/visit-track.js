/* Count one visit to the home page (FeedPulse pixel; no cookies). */
(function () {
  var s = document.currentScript, id = s && s.dataset.site;
  if (!id || /^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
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
