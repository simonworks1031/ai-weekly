// 카드뉴스 페이지 동작
// - 주소에 #c3 처럼 카드 번호가 있으면 그 카드 1장만 1080x1350으로 표시(PNG 렌더링용)
// - 없으면 모든 카드를 화면 폭에 맞춰 축소해 보여줌(웹 보기)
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

  function fit() {
    slides.forEach(function (s) {
      var frame = s.querySelector('.frame');
      var card = s.querySelector('.card');
      if (!frame || !card) return;
      card.style.transform = 'scale(' + frame.clientWidth / 1080 + ')';
    });
  }
  window.addEventListener('resize', fit);
  fit();
})();
