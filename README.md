# Vision Model Baselines URL compatibility

This account site links to the [Vision Model Baselines project](https://gatheluck.github.io/VisionModelBaselines/). The separate [/pages-migration-probe/](https://gatheluck.github.io/pages-migration-probe/) page lets maintainers verify the account site independently.

The old address under `/10YearVisualSSL/` forwards HTML pages to the new project with their query strings and fragments. With JavaScript disabled, the archived Overview and Leaderboard remain readable and provide links to the new address. Old figure, data and image URLs still serve their original files.

The archive in `site/10YearVisualSSL/` is based on project Pages deployment [`c939b5d`](https://github.com/gatheluck/VisionModelBaselines/actions/runs/46448149431). The integrity manifest at `tests/public_snapshot.json` records the upstream revision and the published archive's file digests, including forwarding changes and site-name updates. The repository includes the project's license at `site/LICENSE`.

Run `python3 -m unittest discover -s tests -v` and `node --test tests/test_legacy_redirect.cjs` to verify the site. Submit changes through a pull request into `main`. GitHub Actions runs those checks and publishes only `site/` after a successful check on `main`.
