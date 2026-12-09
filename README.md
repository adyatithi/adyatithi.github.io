# Adyatithi

A Hugo site presenting Hindu festivals, vratas and observances — shlokas,
descriptions, names across languages, and timing — browsable by month,
devatā, tithi, nakṣatra and tag.

Live at https://adyatithi.github.io/

## Data source

Content is generated from the [adyatithi](https://github.com/jyotisham/adyatithi)
TOML festival archive via `scripts/build_content.py`, which parses the
source files and derives the site's taxonomies (month/tithi/nakshatra/devata)
from each entry's timing metadata and folder location.

The site currently ships a curated subset of the ~1700 available entries.
To regenerate `content/festivals/`:

```sh
python3 scripts/build_content.py --data-dir /path/to/adyatithi --limit 110
# or, for the full dataset:
python3 scripts/build_content.py --data-dir /path/to/adyatithi --all
```

The script reads adyatithi's TOML entries, i.e. jyotisham/adyatithi up to b3f6ee0;
adyatithi moved them to Hugo-style Markdown at 8ff2918 (its `content` branch, now the
default), which the script does not read yet. Point `--data-dir` at a TOML checkout
(`git -C <adyatithi> checkout b3f6ee0a4b1e30214cccbc6113d8da41d99f9c36`). Run against data it
cannot read, or that would yield under half the current pages, it stops without writing
anything (`--force` overrides the latter; `--dry-run` writes nothing). `python -m pytest
scripts` tests it; the *Content check* workflow runs the tests, and weekly a dry run against
adyatithi's default branch.

Commit the resulting changes under `content/festivals/` — the GitHub Actions
workflow just builds whatever is committed, it does not re-run the pipeline.

## Local development

```sh
hugo server -D
```
