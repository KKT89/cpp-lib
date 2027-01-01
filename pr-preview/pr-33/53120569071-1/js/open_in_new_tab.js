// 外部リンクを新しいタブで開く（ページ遷移のたびに実行）
document$.subscribe(({ body }) => {
  for (const link of body.querySelectorAll("a[href]")) {
    if (link.host !== location.host) {
      link.target = "_blank";
      link.rel = "noopener";
    }
  }
});
