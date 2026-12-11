/* Contact page: draw home-page visitors by country (read-only; does not count a visit). */
(function () {
  var box = document.getElementById('vm');
  if (!box) return;
  var svgNS = 'http://www.w3.org/2000/svg';
  var pins = box.querySelector('.vm-pins');
  var head = box.querySelector('.vm-head');
  var tip = box.querySelector('.vm-tip');
  var list = box.querySelector('.vm-countries');
  var refs = box.querySelector('.vm-refs');

  function fmtDate(s) {
    var d = new Date(s);
    return isNaN(d) ? '' : d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }
  function li(parent, label, n) {
    var e = document.createElement('li');
    var a = document.createElement('span'); a.textContent = label;
    var b = document.createElement('b'); b.textContent = n.toLocaleString();
    e.appendChild(a); e.appendChild(b); parent.appendChild(e);
  }
  function host(r) {
    try { r = new URL(r).hostname; } catch (e) {}
    return String(r).replace(/^www\./, '');
  }

  Promise.all([
    fetch('https://feed-pulse.com/api/public/site/' + box.dataset.domain, { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }),
    fetch(box.dataset.centroids).then(function (r) { return r.json(); })
  ]).then(function (res) {
    var st = res[0], cen = res[1];
    var total = Number(st.total_visits) || 0;
    head.textContent = total.toLocaleString() + ' visit' + (total === 1 ? '' : 's') + (st.since ? ' since ' + fmtDate(st.since) : '') +
      (st.online_now ? ' · ' + st.online_now + ' online' : '');

    var countries = (st.countries || []).slice().sort(function (a, b) { return b.count - a.count; });
    var max = countries.length ? countries[0].count : 1;
    countries.slice().reverse().forEach(function (c) {
      var p = cen[c.country_code];
      if (!p) return;
      var dot = document.createElementNS(svgNS, 'circle');
      dot.setAttribute('cx', p[0]); dot.setAttribute('cy', p[1]);
      dot.setAttribute('r', (1.6 + 3.4 * Math.sqrt(c.count / max)).toFixed(2));
      dot.setAttribute('class', 'vm-dot');
      var label = (c.country_name || c.country_code) + ' · ' + c.count.toLocaleString();
      dot.addEventListener('mouseenter', function () { tip.textContent = label; tip.hidden = false; });
      dot.addEventListener('mouseleave', function () { tip.hidden = true; });
      var t = document.createElementNS(svgNS, 'title'); t.textContent = label; dot.appendChild(t);
      pins.appendChild(dot);
    });

    countries.slice(0, 5).forEach(function (c) { li(list, c.country_name || c.country_code, c.count); });
    list.parentNode.hidden = !countries.length;
    var r = (st.referrers || []).filter(function (x) { return x && x.value; }).slice(0, 5);
    r.forEach(function (x) { li(refs, x.value === 'direct' ? 'Direct' : host(x.value), Number(x.count) || 0); });
    refs.parentNode.hidden = !r.length;
  }).catch(function () { head.textContent = 'Visitor data unavailable'; });
})();
