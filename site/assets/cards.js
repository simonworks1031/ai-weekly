// 카드뉴스 페이지 동작
// - 주소에 #c3 처럼 카드 번호가 있으면 그 카드 1장만 1080x1350으로 표시(PNG 렌더링용)
// - 없으면 카드를 한 장씩 넘겨 보는 캐러셀(웹 보기): 휴대폰은 스와이프, PC는 화살표 버튼·키보드 ←→
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var id = location.hash.slice(1);
  var target = id && document.getElementById(id);

  if (target) {
    document.body.classList.add('single');
    var slide = target.closest('.slide');
    if (slide) slide.classList.add('active');
    return;
  }

  // 뉴스 카드(제목에 원문 링크가 있는 카드) 아래에 "원문 기사 보기" 버튼 추가
  slides.forEach(function (s) {
    var link = s.querySelector('.news-title a[href^="http"]');
    var frame = s.querySelector('.frame');
    if (!link || !frame || s.querySelector('.cta')) return;
    var btn = document.createElement('a');
    btn.className = 'cta';
    btn.href = link.href;
    btn.target = '_blank';
    btn.rel = 'noopener';
    btn.textContent = '원문 기사 보기 ↗';
    frame.insertAdjacentElement('afterend', btn);
  });

  // ---------- 캐러셀 구성 ----------
  var track = document.querySelector('.slides');
  if (!track || slides.length === 0) return;
  var n = slides.length;
  document.body.classList.add('carousel');

  var viewer = document.createElement('div');
  viewer.className = 'viewer';
  track.parentNode.insertBefore(viewer, track);
  viewer.appendChild(track);

  var bar = document.createElement('div');
  bar.className = 'slide-bar';
  var pipsHtml = '';
  for (var i = 0; i < n; i++) pipsHtml += '<button type="button" aria-label="' + (i + 1) + '번 카드"></button>';
  bar.innerHTML = '<span class="count"><b>1</b> / ' + n + '</span><span class="pips">' + pipsHtml + '</span>';
  viewer.parentNode.insertBefore(bar, viewer);
  var countEl = bar.querySelector('.count b');
  var pips = Array.prototype.slice.call(bar.querySelectorAll('.pips button'));

  function arrow(cls, label, text) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'nav ' + cls;
    b.setAttribute('aria-label', label);
    b.textContent = text;
    viewer.appendChild(b);
    return b;
  }
  var prev = arrow('prev', '이전 카드', '‹');
  var next = arrow('next', '다음 카드', '›');

  var idx = 0;
  var settle = null;
  function go(i) {
    i = Math.max(0, Math.min(n - 1, i));
    idx = i;
    render();
    var left = i * track.clientWidth;
    track.scrollTo({ left: left, behavior: 'smooth' });
    // 부드러운 스크롤이 동작하지 않는 환경 대비: 잠시 뒤 위치를 바로 맞춤
    clearTimeout(settle);
    settle = setTimeout(function () {
      if (Math.abs(track.scrollLeft - left) > 2) track.scrollLeft = left;
    }, 450);
  }
  function render() {
    countEl.textContent = idx + 1;
    pips.forEach(function (p, k) { p.classList.toggle('on', k === idx); });
    prev.disabled = idx === 0;
    next.disabled = idx === n - 1;
  }
  // 스와이프로 넘겼을 때 현재 카드 번호 갱신 (스크롤이 멈춘 뒤 확정)
  var scrollEnd = null;
  track.addEventListener('scroll', function () {
    clearTimeout(scrollEnd);
    scrollEnd = setTimeout(function () {
      var i = Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
      if (i !== idx) { idx = i; render(); }
    }, 120);
  });
  prev.addEventListener('click', function () { go(idx - 1); });
  next.addEventListener('click', function () { go(idx + 1); });
  pips.forEach(function (p, k) { p.addEventListener('click', function () { go(k); }); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { go(idx - 1); e.preventDefault(); }
    if (e.key === 'ArrowRight') { go(idx + 1); e.preventDefault(); }
  });

  // 카드 크기 맞추기 + 화살표를 카드 세로 가운데에 배치
  function fit() {
    slides.forEach(function (s) {
      var frame = s.querySelector('.frame');
      var card = s.querySelector('.card');
      if (!frame || !card) return;
      card.style.transform = 'scale(' + frame.clientWidth / 1080 + ')';
    });
    var f = slides[0].querySelector('.frame');
    if (f) {
      var top = f.offsetTop + f.offsetHeight / 2;
      prev.style.top = next.style.top = top + 'px';
    }
    track.scrollLeft = idx * track.clientWidth;
  }
  window.addEventListener('resize', fit);
  fit();
  render();
})();
