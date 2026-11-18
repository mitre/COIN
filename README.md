# COIN unified specification

Working revision `unified-draft-4`, 15 November 2026. The canonical source contains
a domain-neutral Base, shared components, PA specialization, HTTP/JSON binding,
schemas, examples, conformance vectors, and test migration inventory.

## Preview on Windows

Double-click `Open-Preview.cmd` in this repository. It builds the publication
version with pinned Hugo 0.166.0 and opens a local HTTP preview, normally
`http://127.0.0.1:1313/`. The templates, styles, scripts, production environment,
and minification match publication; the local hostname replaces the public URL.
Use the HTTP address to view the site so navigation and assets resolve correctly.

Generated HTML stays in `public/`. The ignored `.preview/` folder contains the
verified Hugo tool, build cache, server state, and logs. Python 3 is required;
the launcher downloads and verifies Hugo if its project-local copy is missing.
Run the launcher again after edits to rebuild. An existing preview is reused.
Double-click `Stop-Preview.cmd` to stop this repository's preview server.

## Review and validate

```sh
python -m pip install -r conformance/requirements.txt
python -B conformance/check.py
python -B -m unittest discover -s conformance/tests -v
python -B conformance/acid/run.py --output /path/to/new-review-run
hugo --minify
```

The top-level navigation starts with Introduction, Base Specification, and Prior
Authorization Specification. `public/` is generated output. The default-branch
publishing rules are unchanged; the unified work is developed on `unified-spec`.

`conformance/` contains offline tooling. Published schemas/examples/vectors live
under `static/` and are copied by Hugo without rewriting. `provenance/` identifies
source revisions and preservation boundaries. Full research cohorts remain in
the separate COIN research repository. The PA sandbox consumes a fingerprinted
package; a schema or synthetic-vector pass is not endpoint conformance.

See `content/migration/index.md` for design decisions and migration boundaries.

After editing contracts or normative pages, review the changes and explicitly run
`python -B scripts/update-conformance-lock.py`, then rerun the checks. Validation
never silently refreshes the fingerprint. The sandbox's
`scripts/update-spec-package.py --spec-repo PATH` selects the reviewed package.

The current [validation record](validation/unified-draft-4.json) identifies the
package, exercised checks, preservation checks, and remaining runtime work.
Read the [critical review](reviews/critical-review.md), the
[generated conversations](reviews/acid-unified-draft-4/base-editorial/conversations.md), and
the [standards-readiness page](content/status/index.md). The initial draft and its
validation remain archived; historical results are not reassigned to this revision.

## Notice

©2026 The MITRE Corporation. ALL RIGHTS RESERVED. Approved for Public Release;
Distribution Unlimited. Public Release Case Number 26-2020
