# molsemble

molsemble is planned as a Python/CLI package for explicit, restartable molecular
ensemble workflows that preserve computational chemistry artifacts and export
structured computational-result and provenance tables for ML-oriented chemistry
work.

## Status

molsemble is currently pre-alpha and design-controlled. This repository contains
project-control documents and the minimal Python package skeleton only.

No real workflow functionality is implemented yet. The package does not yet load
workflow YAML, read systems CSV files, generate conformers, run ORCA, manage run
directories, resume calculations, or export result tables.

## Development Setup

Use Python 3.11 or newer. Because the project uses a `src/` layout, install
the editable development extra before running validation commands.

```bash
python -m pip install -e '.[dev]'
```

Validation commands for the current skeleton should run through the same Python
environment used for installation:

```bash
python -c "import molsemble"
python -m pytest
python -m ruff check src tests
```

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
