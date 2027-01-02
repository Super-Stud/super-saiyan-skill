---
name: catalog-skill
description: Convert a course catalog CSV into the JSON format used by the review application.
---

# Catalog Import

Run `python3 convert.py catalog.csv`. The input is a spreadsheet export with columns `id,title,note`. Headers may be in a different order. IDs, titles and notes are strings, not numbers; preserve the written content. Empty notes are allowed. The review application expects a JSON array with precisely those keys, in the same record order as the input.
