/* A Letter Home · lite YouTube player (click-to-load). Nothing is requested from YouTube until the visitor presses play:
   the poster is a local image; on click (or Enter/Space on the button) an iframe from youtube-nocookie.com replaces it. */
(function () {
  "use strict";
  function load(box) {
    if (box.dataset.loaded) return;
    box.dataset.loaded = "1";
    var f = document.createElement("iframe");
    f.className = "ytlite__frame";
    f.src = box.dataset.list
      ? "https://www.youtube-nocookie.com/embed/videoseries?list=" + encodeURIComponent(box.dataset.list) + "&autoplay=1&rel=0"
      : "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(box.dataset.yt) + "?autoplay=1&rel=0";
    f.title = box.dataset.title || "YouTube video";
    f.loading = "lazy";
    f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    f.allowFullscreen = true;
    f.setAttribute("allowfullscreen", "");
    f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    box.replaceChildren(f);
    f.focus({ preventScroll: true });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".ytlite__btn");
    if (b) load(b.closest(".ytlite"));
  });
})();
