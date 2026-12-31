# Third-party notices

Parts of this skill collection derive from the following projects.

## pstack

- Author: Lauren Tan
- Source: https://github.com/cursor/plugins/tree/main/pstack
- License: MIT. See [`LICENSES/pstack-MIT.txt`](LICENSES/pstack-MIT.txt).

The derived skills have been modified for host portability, bounded local model routing, explicit delivery authorization, and repository-owned pull-request workflows.

## mattpocock/skills

- Author: Matt Pocock
- Source: https://github.com/mattpocock/skills
- License: MIT. See [`LICENSES/mattpocock-skills-MIT.txt`](LICENSES/mattpocock-skills-MIT.txt).

The derived skills have been combined with Agent mode and adapted to the repository's tracker, domain documentation, implementation, and delivery workflows. `spec-standards-review` derives from upstream `code-review`, renamed so it does not collide with Claude Code's built-in `/code-review`. `epic` replaces the ported `to-spec` and `to-tickets`. The vertical and expand–contract cuts in `orchestrate/references/slicing.md` derive from `to-tickets`.

## cursor-team-kit

- Author: Cursor
- Source: https://github.com/cursor/plugins/tree/main/cursor-team-kit
- License: MIT. See [`LICENSES/cursor-team-kit-MIT.txt`](LICENSES/cursor-team-kit-MIT.txt).

`thermo-nuclear-code-quality-review` is ported from upstream commit `5866df5`. It names its review scope and reports findings without editing code unless the user asks. The developer-setup and feature-gate checks in `orchestrate` are adapted from the `thermo-nuclear-review` skill in Cursor's [`thermos`](https://github.com/cursor/plugins/tree/main/thermos) plugin.

## marketingskills

- Author: Corey Haines
- Source: https://github.com/coreyhaines31/marketingskills
- License: MIT. See [`LICENSES/marketingskills-MIT.txt`](LICENSES/marketingskills-MIT.txt).

The `copywriting` and `copy-editing` skills include their upstream reference files and evaluations.
