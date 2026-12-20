# Adyatithi

A Hugo site presenting Hindu festivals, vratas and observances — shlokas,
descriptions, names across languages, and timing — browsable by month,
devatā, tithi, nakṣatra and tag.

Live at https://adyatithi.github.io/

## Data source

Content is generated from the [adyatithi](https://github.com/jyotisham/adyatithi)
festival archive via `scripts/build_content.py`, which parses the
source files and derives the site's taxonomies (month/tithi/nakshatra/devata)
from each entry's timing metadata and folder location.

It reads adyatithi's Hugo-style Markdown entries (its `content` branch, the
default since 8ff2918), and also the TOML of earlier versions. To regenerate
`content/festivals/` from a checkout of adyatithi's `content` branch:

```sh
python3 scripts/build_content.py --data-dir /path/to/adyatithi --all
# or a curated subset (the highest-scoring N entries):
python3 scripts/build_content.py --data-dir /path/to/adyatithi --limit 110
```

The site ships the full set (`--all`). Run against data it cannot read, or that
would yield under half the current pages, the script stops without writing
anything (`--force` overrides the latter; `--dry-run` writes nothing). `python -m
pytest scripts` tests it; the *Content check* workflow runs the tests, and weekly
a dry run against adyatithi's default branch.

Commit the resulting changes under `content/festivals/` — the GitHub Actions
workflow just builds whatever is committed, it does not re-run the pipeline.

## Local development

```sh
hugo server -D
```
