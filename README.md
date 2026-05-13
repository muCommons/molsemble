# molsemble

molsemble is planned as a Python/CLI package for explicit, restartable molecular
ensemble workflows that preserve computational chemistry artifacts and export
structured computational-result and provenance tables for ML-oriented chemistry
work.

## Status

molsemble is currently pre-alpha and design-controlled. This repository contains
project-control documents, a minimal Python package skeleton, the first
backend-neutral core record/vocabulary layer, and an initial config-loading
layer.

No real workflow execution functionality is implemented yet. The package can
load workflow YAML and systems CSV/TSV inputs into validated records, but it does
not yet generate conformers, parse SMILES chemically, run ORCA, manage run
directories, resume calculations, or export result tables.

## Development Setup

Use Python 3.11 or newer. Because the project uses a `src/` layout, install
the editable development extra before running validation commands.

```bash
python -m pip install -e '.[dev]'
```

Validation commands for the current core/config layers should run through the
same Python environment used for installation:

```bash
python -c "import molsemble; import molsemble.core; import molsemble.config"
python -m pytest
python -m ruff check src tests
python -m pip check
```

## Implemented Core Layer

The current package includes `molsemble.core`, which provides backend-neutral
Pydantic record models, status/product/artifact vocabulary, ID helpers, and
deterministic fingerprint helpers. These records are infrastructure for future
workflow/config/storage/backend work; they do not execute chemistry workflows by
themselves.

## Implemented Config Layer

The current package includes `molsemble.config`, which can load user-authored
workflow YAML and systems CSV/TSV inputs into validated config/core records.
Workflow IDs and stage IDs are local provenance anchors; workflow IDs default to
`workflow_001`, and omitted stage IDs are generated deterministically as
`stage_001`, `stage_002`, and so on.

Systems tables currently require explicit `entry_id`, `system_id`, `smiles`,
`charge`, and `multiplicity` columns. The config layer validates table shape,
required fields, duplicate IDs, simple scalar types, and known product
vocabulary, but it does not parse SMILES chemically or validate backend
capabilities.

## First Alpha Scope

The first alpha is intended to cover CSV + SMILES input, YAML workflow
configuration, RDKit conformer generation, ORCA geometry optimization, ORCA
single-point calculation stages, filesystem provenance, restart/resume, and
structured computational-product export.

## First Alpha Exclusions

The first alpha excludes SDF input, general XYZ/OpenXYZ input, xTB, CREST,
Multiwfn, ORCA frequencies, `.orcacosmo` generation, Gaussian, Psi4, PySCF,
native Slurm execution, database storage, dedicated molsemble-level pruning,
connectivity/stereochemistry validation, and user-facing derived/follow-up runs.

## License

molsemble is licensed under LGPL-3.0-or-later. The repository includes the LGPL
notice in `LICENSE.md` and the canonical GPL/LGPL license texts in `COPYING` and
`COPYING.LESSER`.
