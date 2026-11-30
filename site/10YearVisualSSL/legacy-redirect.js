(() => {
  const oldRoot = "/10YearVisualSSL/";
  if (!location.pathname.startsWith(oldRoot)) return;

  const routes = {
    "": [""],
    "index.html": ["index.html"],
    "leaderboard.html": ["leaderboard.html"],
    "paper.html": ["index.html"],
    "history.html": ["leaderboard.html", "#history"],
    "control.html": ["leaderboard.html", "#controlled"],
    "extended.html": ["leaderboard.html", "#figure-five"],
  };
  const route = location.pathname.slice(oldRoot.length);
  if (!Object.hasOwn(routes, route)) return;

  const [page, defaultHash = ""] = routes[route];
  location.replace("/VisionModelBaselines/" + page + location.search + (location.hash || defaultHash));
})();
