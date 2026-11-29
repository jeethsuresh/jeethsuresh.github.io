# Gravitas project websites

Public project directory: https://jeethsuresh.github.io/

The current public application repositories publish their own project sites. This repository publishes the directory plus the Morsel and Railyard websites at `/morsel/` and `/railyard/`. Their application repositories remain private; only curated documentation and branding assets are included here.

Edit the editorial JSON in `projects/`, the renderer in `scripts/template.py`, and the static assets in `site/`. Regenerate and validate with:

```sh
python3 scripts/build.py
python3 scripts/build.py --check
```

Main automatically publishes GitHub Pages after validation. Pull requests only validate. App releases stay in their original repositories; downloads and Bazaar links use the destinations shown on each project page. `integration.json` is a documentation snapshot, not a live PCR registration. Public project pages link to the reviewed source revision; a private source link requires repository access.
