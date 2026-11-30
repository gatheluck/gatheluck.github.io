const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const origin = "https://gatheluck.github.io";
const source = path.join(__dirname, "../site/10YearVisualSSL/legacy-redirect.js");
const cases = [
  ["", ""],
  ["index.html?view=1#acknowledgments", "index.html?view=1#acknowledgments"],
  ["index.html?theme=dark#unified?task=coco", "index.html?theme=dark#unified?task=coco"],
  ["leaderboard.html?view=1#scores", "leaderboard.html?view=1#scores"],
  ["paper.html?utm_source=email%2Fnotes#geometry", "index.html?utm_source=email%2Fnotes#geometry"],
  ["history.html?view=1#scores", "leaderboard.html?view=1#scores"],
  ["history.html", "leaderboard.html#history"],
  ["control.html?view=1", "leaderboard.html?view=1#controlled"],
  ["extended.html?view=1#matrix", "leaderboard.html?view=1#matrix"],
  ["extended.html", "leaderboard.html#figure-five"],
];

function target(route) {
  const location = new URL(route, origin);
  const calls = [];
  location.replace = destination => calls.push(new URL(destination, origin).href);
  vm.runInNewContext(fs.readFileSync(source, "utf8"), { location });
  return calls;
}

for (const [legacy, canonical] of cases) {
  test(`forwards /${legacy} with its route state`, () => {
    assert.deepEqual(target("/10YearVisualSSL/" + legacy), [origin + "/VisionModelBaselines/" + canonical]);
  });
}

test("ignores the destination site, probe and direct asset URLs", () => {
  for (const route of ["/VisionModelBaselines/index.html", "/pages-migration-probe/", "/10YearVisualSSL/figure-7.png"]) {
    assert.deepEqual(target(route), []);
  }
});
