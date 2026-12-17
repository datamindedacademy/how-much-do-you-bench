---
name: python-data-io
description: Use for Python file parsing, normalizing multiple formats, reporting, backfills and retry-safe exports.
---
Read the function contract, relevant local documentation and samples for EACH format before editing. Follow referenced pages for field meanings, units, defaults and exclusions. Implement the rules in code. Inspect content and headers, handle formatted numbers, skip totals, distinguish missing values from zero. Aggregate at the requested grain; only deduplicate by a documented identity. Verify exact keys, types, ordering and totals on every format.

For snapshot exports, derive the interval from the requested period, using inclusive start and exclusive next start. Preserve source data, CLI, header and deterministic order. Rebuild from source on retry. Write to a unique tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) outside watched patterns. Flush and close successfully before os.replace(tmp, target). Clean up only your temporary file on error and propagate failure. Never truncate the published file first.

Check retries and boundaries on scratch data. Verify failed writes preserve old outputs and publish nothing new. Regenerate all requested artifacts and compare them with source rows before finishing.
