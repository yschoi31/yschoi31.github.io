/* Storyboard: GIF-like scene player for inline SVG explainers.
   Markup: <figure class="sb"><div class="sb-stage"><svg> <g class="sc" data-title=".." data-cap=".."> ... </g> ... </svg></div></figure>
   Scenes auto-advance; hover pauses; step buttons jump. */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setup(fig) {
    var scenes = Array.prototype.slice.call(fig.querySelectorAll('.sc'));
    if (!scenes.length) return;
    var dur = parseInt(fig.getAttribute('data-interval') || '5200', 10);
    var steps = document.createElement('div');
    steps.className = 'sb-steps';
    var cap = document.createElement('figcaption');
    cap.className = 'sb-cap';
    var btns = scenes.map(function (sc, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'sb-step';
      b.innerHTML = '<span class="sb-num">' + (i + 1) + '</span>' + (sc.getAttribute('data-title') || 'Step ' + (i + 1)) +
        '<span class="sb-bar"><i></i></span>';
      b.addEventListener('click', function () { show(i, true); });
      steps.appendChild(b);
      return b;
    });
    fig.appendChild(steps);
    fig.appendChild(cap);

    function durOf(i) { return parseInt(scenes[i].getAttribute('data-dur') || dur, 10); }
    var cur = -1, timer = null, paused = false;
    function show(i, user) {
      scenes.forEach(function (sc, j) { sc.classList.toggle('on', j === i); });
      btns.forEach(function (b, j) {
        b.classList.toggle('on', j === i);
        b.classList.toggle('done', j < i);
        var bar = b.querySelector('.sb-bar i');
        bar.style.animation = 'none';
        void bar.offsetWidth;
        bar.style.animation = '';
        bar.style.animationDuration = durOf(i) + 'ms';
      });
      cap.innerHTML = scenes[i].getAttribute('data-cap') || '';
      cur = i;
      schedule();
    }
    function schedule() {
      clearTimeout(timer);
      if (reduce || paused) return;
      timer = setTimeout(function () { show((cur + 1) % scenes.length); }, durOf(cur));
    }
    fig.addEventListener('mouseenter', function () { paused = true; fig.classList.add('paused'); clearTimeout(timer); });
    fig.addEventListener('mouseleave', function () { paused = false; fig.classList.remove('paused'); schedule(); });
    if (reduce) fig.classList.add('paused');
    show(0);
  }

  function init() { Array.prototype.forEach.call(document.querySelectorAll('figure.sb'), setup); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
