# Independent review retention

Original report/source/command logs are retained unchanged. Paths in original
logs refer to the frozen /tmp review directory. Compiled binaries, object files,
exported base/head snapshots and copied dependencies/policies are omitted from
this source-evidence subset; original identity/manifest files may name those
omitted files. Git revisions, source hashes and dependency versions identify
them. The full review directory remains available locally.

Compressed TSV corpora retain their original bytes; expand with gzip -dk before
running the original scripts. Original scripts recreate exported Git snapshots
and may require adjusting their temporary root. retained-files.json hashes this
subset, not the omitted original archive. Reports state their own limits.
