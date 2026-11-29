# Vision Baselines URL compatibility

This account site links to the [live Vision Baselines project](https://gatheluck.github.io/10YearVisualSSL/). The separate `/pages-migration-probe/` page lets maintainers check the account site while the project site is active.

Use `python3 -m unittest discover -s tests -v` to verify the local site. Submit changes through a pull request into `main`. GitHub Actions runs the same checks on the proposed changes and publishes only `site/` after a successful check on `main`.

Use a separate reviewed change to activate any migration redirect after the new project address is verified. Existing project links remain on the current address.
