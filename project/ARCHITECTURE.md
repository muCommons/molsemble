# molsemble Architecture

This document records the planned implementation architecture for molsemble. It should be updated through explicit decisions and ADRs when the architecture changes.

## 1. Architecture stance

molsemble should be organized around workflow semantics and backend-neutral records, not around ORCA, RDKit, or any other single program.

The main flow is:

```text
Workflow config
  -> validated Workflow
  -> execution plan
  -> Jobs and Attempts
  -> Products and Artifacts
  -> manifests and registries
  -> exports and reports
```

Core contracts should be implemented before chemistry-specific backends dominate the codebase.

## 2. Proposed package layout

```text
src/molsemble/
  __init__.py

  cli/
    __init__.py
    main.py

  config/
    __init__.py
    errors.py
    loaders.py
    models.py
    # presets.py  # post-alpha, do not create in alpha unless explicitly tasked

  core/
    __init__.py
    ids.py
    models.py
    products.py
    statuses.py
    fingerprints.py
    validation_records.py

  workflow/
    __init__.py
    errors.py
    stage_kinds.py
    planner.py
    workflow.py      # later, if a dedicated workflow-service module is needed
    dependencies.py
    targets.py
    availability.py
    readiness.py
    traversal.py     # later: scheduler traversal policies over ready work
    executor.py      # later
    reuse.py         # later

  storage/
    __init__.py
    atomic.py
    checksums.py
    errors.py
    manifests.py
    registry.py
    run_store.py
    # layout.py     # later, when nested run layout is implemented
    # artifacts.py  # later, when artifact registration semantics are added

  backends/
    __init__.py
    base.py
    registry.py

    internal/
      __init__.py
      input_import.py
      export.py
      report.py
      validation.py

    fake/
      __init__.py
      backend.py

    rdkit/
      __init__.py
      conformers.py
      io.py

    orca/
      __init__.py
      backend.py
      input_writer.py
      runner.py
      parser.py
      products.py
      environment.py

  execution/
    __init__.py
    local.py
    process.py
    resources.py

  export/
    __init__.py
    tables.py
    provenance.py
    reports.py

  errors.py
  logging_utils.py
```

This layout is a target architecture, not a command to create every module in the first setup task.

## 3. Dependency stance

Target Python version for alpha is Python 3.11 or newer.

Alpha should keep dependencies deliberate, not necessarily minimal at all costs.

Accepted runtime dependencies:

- Pydantic v2 for backend-neutral core record validation, JSON
  serialization, and future manifest/registry records;
- PyYAML for user-authored workflow configuration loading.

Candidate runtime dependencies for later alpha phases:

- RDKit as the standard alpha chemistry dependency, because CSV + SMILES ->
  RDKit conformers is the primary alpha path.

Possible phase-specific or optional dependencies:

- pandas if molsemble table I/O/export functionality justifies it;
- Click or Typer when CLI implementation starts.

Important distinction:

- RDKit is part of the standard alpha installation by the first alpha release,
  but imports must be localized to RDKit-specific modules and tests.
- Importing `molsemble` must not import Pydantic, PyYAML, RDKit, or backend
  modules.
- Importing `molsemble.core` may import Pydantic, but must not import PyYAML,
  RDKit, or backend modules.
- Importing `molsemble.config` may import Pydantic and PyYAML, but must not
  import RDKit or backend modules.
- Importing `molsemble.workflow` must import only lightweight workflow
  vocabulary and must not import RDKit, backend implementations, config, storage,
  or YAML.
- Importing `molsemble.workflow.planner` may import backend contract/registry
  classes, but must not import runtime-heavy backend implementations, config,
  storage, YAML, RDKit, or ORCA-specific modules.
- Importing `molsemble.storage` must not import RDKit.
- Importing `molsemble.storage` may import Pydantic-backed core/storage records,
  but must not import PyYAML, `molsemble.config`, RDKit, or backend modules.
- Core records must not contain RDKit molecule objects.
- Pandas should not be added merely because RDKit is present or assumed to
  provide it transitively. If pandas is used, it should serve user-facing table
  handling, not storage identity or core workflow semantics.

Pydantic must not become a hidden ORM or workflow engine. Core orchestration
logic should remain independent of Pydantic-specific behavior.

No database dependency is required in alpha.

No external QChem program is a Python package dependency. ORCA, xTB, Multiwfn, Gaussian, CREST, and similar tools are configured as external executables or wrapper scripts.

## 4. Core layer

The `core/` package defines backend-neutral records and shared vocabulary. This
package now exists and uses Pydantic v2 for strict record validation and JSON
serialization.

Responsibilities:

- Entry/System/Conformer records;
- Workflow/Stage/Job/Attempt records;
- Product/Artifact/Validation records;
- status enums and failure categories;
- product types and artifact types;
- ID generation helpers;
- fingerprint helpers.

Core records should be serializable and backend-neutral. For example, `SystemRecord` should not store an RDKit molecule object.

Importing `molsemble` or `molsemble.core` should not import backend-heavy libraries such as RDKit.

## 5. Config layer

The `config/` package handles user-facing input. The initial config layer now
exists and is intentionally structural rather than chemical or executable.

Responsibilities:

- load and validate YAML workflow configs;
- load and validate CSV/TSV systems tables;
- normalize workflow configs into config models plus `WorkflowRecord` and
  `StageRecord` objects;
- normalize systems tables into `EntryRecord` and `SystemRecord` objects;
- reject unsupported alpha input modes;
- keep presets post-alpha unless an explicit task adds them later.

Alpha supports CSV/TSV + SMILES systems tables. SDF, XYZ, and OpenXYZ are
post-alpha.

Config loading should validate table shape, required columns, simple data types,
duplicate IDs, known product vocabulary in `consumes`/`produces`, and basic
workflow config structure. Chemical parseability of SMILES belongs to the RDKit
backend or an explicit RDKit preflight operation, not to generic table loading.
Backend names and operation names remain strings at this layer; backend
capability validation belongs to the workflow/backend layers.

Workflow IDs and stage IDs in config records are local provenance anchors. Users
may omit `workflow_id`, which defaults to `workflow_001`, and may omit
`stage_id`, which is generated deterministically from stage order as
`stage_001`, `stage_002`, and so on. These IDs are not global run identities;
future run storage should introduce a separate run identity and may also record
workflow fingerprints.

Systems tables require explicit `entry_id` and `system_id` in alpha. Automatic
entry/system ID generation is deferred until a deliberate ID policy exists.

## 6. Workflow layer

The `workflow/` package is the core orchestration layer. The current
implementation contains the StageKind vocabulary, the first workflow-planning
skeleton, stage-level dependency-resolution policies, a traversal-neutral target
catalog, a target-aware product-availability lookup layer, and an input-readiness
frontier layer.

Implemented responsibilities:

- define the initial accepted StageKinds:
  `conformer_generation`, `geometry_optimization`, and
  `single_point_calculation`;
- provide `WorkflowPlanningError`;
- provide behavior-light immutable `ResolvedStage` records;
- provide immutable `WorkflowPlan` records;
- build in-memory workflow plans with `build_workflow_plan(...)`;
- validate workflow/stage identity and canonical stage indexes;
- validate backend capability compatibility through operation registries;
- resolve effective consumes/produces contracts;
- perform coarse upstream ProductType availability checks;
- provide `DependencyResolutionMode` with `STRICT` and `PIPELINE` policies;
- provide behavior-light immutable `StageDependency` records;
- provide immutable `WorkflowDependencyPlan` records;
- resolve stage-level ProductType dependencies with
  `resolve_stage_dependencies(...)`;
- provide behavior-light immutable `ExecutionTarget` records;
- provide immutable `TargetCatalog` records;
- build traversal-neutral target catalogs with `build_target_catalog(...)`;
- provide target grouping queries by scope, entry, and system;
- provide immutable `ProductAvailabilityIndex` records;
- build target-aware product availability indexes with
  `build_product_availability_index(...)`;
- query available products by exact target, optional ProductType, and optional
  producer stage ID;
- provide immutable `InputProductRequirement` records;
- provide immutable `StageTargetReadiness` records;
- provide immutable `WorkflowReadinessFrontier` records;
- build target-aware input-readiness frontiers with
  `build_workflow_readiness_frontier(...)`;
- query ready and blocked stage-target pairs by frontier, stage, or target.

Planned responsibilities:

- explicit dependency-selector syntax;
- exact product-instance dependency resolution;
- create execution plans for currently available targets;
- expand stages over systems/conformers without hardcoding one traversal order;
- scheduler traversal policies over ready work;
- decide reuse/invalidation;
- coordinate execution;
- propagate statuses and blocking behavior.

The workflow layer must not contain ORCA-specific or RDKit-specific logic. The
package-level `molsemble.workflow` import should remain lightweight; the planner
module may depend on backend contract/registry classes but not on backend runtime
implementations. The dependency-resolution module may depend on workflow planner
models, but not on backend runtime implementations, config, storage, YAML, RDKit,
or ORCA-specific modules. The target-catalog module may depend on backend-neutral
core records/products and workflow errors, but not on backend implementations,
config, storage, YAML, RDKit, ORCA-specific modules, or CLI code. The product-
availability module may depend on backend-neutral product records, product/status
vocabulary, workflow errors, and target-catalog records, but not on backend
implementations, config, storage, YAML, RDKit, ORCA-specific modules, or CLI
code. The readiness module may depend on workflow dependency plans, planner
records, target-catalog records, product availability indexes, backend-neutral
product records/vocabulary, and workflow errors, but not on backend runtime
implementations, config, storage, YAML, RDKit, ORCA-specific modules, or CLI
code.

`TargetCatalog` is a validated query view over currently known entry, system,
and conformer targets. It is not a scheduler, job expander, storage reader, or
executor. It exists so later readiness and traversal layers can ask for targets
by scope, entry, or system without revalidating parent relationships or assuming
one traversal order.

`ProductAvailabilityIndex` is a validated query view over known products and a
`TargetCatalog`. It treats only `available` entry-, system-, and
conformer-scoped products as available for exact target-aware lookup. It does not
choose among multiple matching products, infer dependency selectors, read/write
storage, create products, calculate job readiness, or execute backends.

`WorkflowReadinessFrontier` is a validated input-readiness view over a
`WorkflowDependencyPlan` and a `ProductAvailabilityIndex`. It creates one
`StageTargetReadiness` record for each currently known stage-target pair and one
`InputProductRequirement` for each consumed ProductType. It marks no-input
stage-target pairs as ready and consuming stage-target pairs as ready only when
all selected input requirements have at least one matching available product. It
does not create jobs, assign job IDs or paths, choose one input product from
multiple matches, suppress work based on existing outputs, read/write storage,
register products/artifacts, execute backends, or choose scheduler traversal.

Alpha execution may initially implement only `stage_barrier` traversal, where
ready jobs are completed stage by stage across the available dataset. This is a
first implemented policy, not an architectural identity of the workflow engine.
The executor architecture must separate readiness from traversal policy so a
`system_major` policy can later advance one system through as much of the
workflow as possible without changing backend contracts, storage identity, or
product records. Entry-major traversal is deferred unless entry-level execution
semantics become necessary.

## 7. Storage layer

The `storage/` package owns the filesystem run directory. The initial storage
foundation now exists.

Implemented responsibilities:

- create/open basic run directories through `RunStore`;
- write/read `run.json`, `workflow.json`, and `status.json`;
- write/read global JSONL registries under `registry/`;
- validate registry record types and primary-ID uniqueness;
- compute SHA-256 file checksums;
- provide same-directory atomic text/JSON/JSONL writes;
- record a storage schema version in run manifests.

Planned responsibilities not yet implemented:

- nested entry/system/conformer/job/attempt directory layout with path-local
  labels that remain separate from registry identity;
- local job/attempt manifests;
- artifact and product registration semantics;
- incomplete/interrupted attempt-state recording;
- restart/reuse/invalidation policy;
- copying or preserving original input files.

`RunStore` is a storage facade for one concrete run directory. It is not a
workflow runner, planner, or executor. A run directory is a concrete
execution/storage namespace; later resume/retry behavior should reopen the same
run and add attempts for retried jobs rather than silently creating a new run.

Backends should not invent global paths. They should receive an attempt context and write only in controlled directories unless explicit scratch handling is added.

Alpha assumes a single writer for a run directory. A concurrency/locking mechanism is not part of the alpha architecture unless a later design decision adds it.

Nested storage paths may use human-readable local labels such as
`entries/<entry>/systems/<system>/conformers/conf_0004/`, but record identity
must remain registry-driven and globally unambiguous within a run. Remote server
or scratch job names may similarly combine entry, system, conformer, and stage
context into safe slugs; those slugs are not authoritative identity.

## 8. Backend layer

The `backends/` package defines backend operation contracts and built-in backend operations. The first declarative backend foundation now exists.

Implemented responsibilities:

- `BackendOperation` declares backend name, backend-local operation name,
  StageKind, target scope for one logical job, consumed product types, product
  output specs, required settings, fingerprint-relevant settings,
  execution-only settings, expected artifacts, and JSON-compatible metadata;
- `BackendOperationRegistry` registers operation contracts, rejects duplicate
  backend/operation keys, supports lookup and StageKind filtering, and validates
  `StageRecord` backend/operation/kind/product-contract consistency;
- backend operation output specs declare produced ProductType, output
  ProductScope, and OutputMultiplicity;
- explicit stage product contracts are compared as semantic sets and effective
  contracts are normalized to backend-operation order;
- the fake backend declares three capability contracts with target scopes and
  product-output specs: `fake.generate_conformers` targets systems and produces
  one-or-more conformer-level geometries, while `fake.optimize` and
  `fake.single_point` target conformers and produce conformer/job-scoped
  outputs.

Planned responsibilities:

- executable fake backend behavior;
- internal operation declarations;
- RDKit operation declarations and implementation;
- ORCA operation declarations and implementation;
- backend status/error mapping;
- product/artifact creation during execution.

Alpha built-in backend groups:

- internal operations;
- fake backend;
- RDKit backend;
- ORCA backend.

Backends own tool-specific input preparation, execution, completion checks, artifact discovery, parsing, and error mapping. They do not own global workflow policy.

## 9. Internal backend

The internal backend implements molsemble-native operations such as:

- CSV + SMILES input import;
- basic validation records;
- export table generation;
- run reports.

Workflow validation belongs primarily to the workflow/config layers, not to an internal backend operation.

Internal operations should use the same Product/Artifact/Status machinery where appropriate.

## 10. Fake backend

The fake backend is required for testing architecture.

Currently implemented fake operation declarations:

- `fake.generate_conformers` for `conformer_generation`, targeting systems;
- `fake.optimize` for `geometry_optimization`, targeting conformers;
- `fake.single_point` for `single_point_calculation`, targeting conformers.

Future executable fake behavior should provide deterministic operations such as:

- fake conformer generation;
- fake optimization;
- fake property calculation;
- fake failure;
- fake partial success.

The fake backend should prove that new BackendOperations for existing StageKinds can be added without modifying the workflow engine. Adding a genuinely new StageKind is allowed only through an explicit registry/design change, because some StageKinds require new expansion or dependency semantics.

## 11. RDKit backend

The RDKit backend is the first Python-library chemistry backend.

Alpha operation:

- `rdkit.etkdg`

Consumes:

- System record with SMILES;
- RDKit conformer generation settings.

Produces:

- Conformer records;
- geometry products;
- generation summary.

RDKit should not own CSV parsing. CSV parsing belongs to config/internal import.

RDKit imports should be localized to RDKit backend modules and tests.

## 12. ORCA backend

The ORCA backend is the first external CLI QC backend.

Suggested modules:

- `input_writer.py`: create ORCA input files;
- `runner.py`: local subprocess execution;
- `parser.py`: minimal native ORCA parsing;
- `environment.py`: executable/wrapper handling and version checks;
- `products.py`: ORCA-specific product helpers;
- `backend.py`: operation definitions.

Alpha ORCA operations:

- `orca.opt` implementing `geometry_optimization`;
- `orca.sp` implementing `single_point_calculation`.

`orca.opt` produces optimized geometry, final energy, raw output bundle, and GBW artifact if produced.

`orca.sp` produces single-point energy, GBW artifact, Molden artifact when requested, optional electronic-structure artifact bundle metadata, and raw output bundle. Molden generation may require an ORCA conversion utility such as `orca_2mkl`; this belongs to ORCA backend implementation details and must be recorded as provenance.

No ASE parser dependency should be used as the primary ORCA parser. Alpha should use a small native parser for exact alpha needs. cclib and ORCA OPI may be evaluated later.

## 13. Execution layer

Alpha execution is local only.

The execution layer should provide helpers for:

- local subprocess calls;
- command recording;
- working directory control;
- stdout/stderr capture;
- exit code capture;
- start/end timestamps;
- basic resource metadata.

External commands should be executed from argument lists without `shell=True` by default. Wrapper scripts are acceptable executable paths, but molsemble should not construct shell command strings for normal backend execution.

Native Slurm execution is post-alpha. Users can run molsemble inside a Slurm script.

## 14. Export/report layer

The export layer consumes product and artifact registries, not raw backend files directly.

Alpha exports:

- `exports/results.csv` or an equivalent first-alpha result table;
- `exports/results.provenance.jsonl`;
- `reports/run_summary.json`;
- `reports/failed_jobs.csv`.

The exact filenames may be finalized during export implementation. Alpha exports are computational-result/provenance exports, not yet descriptor-rich Multiwfn-style exports.

Exports are user-facing views, not authoritative storage.

## 15. CLI and Python API

The CLI should be a thin wrapper around the internal Python API.

Likely alpha CLI:

```text
molsemble run workflow.yml --systems systems.csv
```

Possibly:

```text
molsemble validate workflow.yml --systems systems.csv
```

The Python API should construct the same internal workflow objects as YAML. There should not be separate notebook and CLI execution architectures.

## 16. Testing architecture

Testing should mirror the architecture.

Normal tests should cover:

- core records;
- config loading;
- StageKind and backend-operation contracts;
- workflow planning;
- fake backend execution;
- storage/manifests/registries;
- restart/reuse/invalidation;
- status layering;
- exports;
- ORCA parser fixtures.

Normal CI must not require ORCA or other external QChem programs.

External tests should be marked explicitly, for example `external_orca`.

The fake backend is required to test the workflow engine without real QC software.

## 17. Architecture anti-patterns

Avoid:

- ORCA-specific assumptions in the workflow engine;
- RDKit-specific assumptions in the input model or core records;
- RDKit or other backend imports at package import time;
- product identity encoded only in path names;
- backend-owned global workflow logic;
- parser failure treated as execution failure;
- export logic reading raw ORCA files directly;
- CLI becoming the main orchestration layer;
- premature plugin system;
- native Slurm abstraction in alpha;
- adding new dependencies without a project decision and tests;
- adding target modules before a task actually needs them.

## 18. Architecture acceptance criteria

Architecture v0.1 is acceptable if it can support:

- CSV + SMILES -> RDKit conformers -> ORCA opt -> ORCA SP/Molden -> export;
- one optimized geometry feeding multiple ORCA SP stages;
- initial stage-barrier traversal without making stage-barrier traversal a
  storage or backend-contract assumption;
- later system-major traversal by changing scheduler policy rather than backend,
  storage, or product identity contracts;
- Ctrl+C/interrupted run followed by safe resume;
- failed ORCA job rerun creating `attempt_002`;
- changed ORCA method invalidating affected products;
- fake backend operation for an existing StageKind added without workflow-engine changes;
- future xTB and Multiwfn backends fitting the same BackendOperation contract.
