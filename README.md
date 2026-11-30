# Vision Baselines URL compatibility

This account site links to the [live Vision Baselines project](https://gatheluck.github.io/10YearVisualSSL/). The separate `/pages-migration-probe/` page lets maintainers check the account site while the project site is active.

Use `python3 -m unittest discover -s tests -v` to verify the local site. Submit changes through a pull request into `main`. GitHub Actions runs the same checks on the proposed changes and publishes only `site/` after a successful check on `main`.

The `site/10YearVisualSSL/` directory contains the static files from the project's verified Pages deployment at [`c939b5d`](https://github.com/gatheluck/10YearVisualSSL/actions/runs/46448149431). The integrity manifest at `tests/public_snapshot.json` records the revision and each file's SHA-256 digest. The HTTP tests verify the complete copy, and the repository includes the project's license at `site/LICENSE`.

Use a separate reviewed change to activate any migration redirect after the new project address is verified. Existing project links remain on the current address. Keep the compatibility copy synchronized with the live project until the migration takes place.
