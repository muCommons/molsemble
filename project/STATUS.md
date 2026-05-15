# molsemble Status

## Current phase

TASK-013 job readiness/frontier model completed after TASK-012
product-instance availability lookup.
Current private pre-alpha workflow is chat-led direct-to-`dev`: accepted task patches may be
committed directly to `dev` as atomic task commits or amended before the next
task starts.

## Design state

Core design is provisionally accepted.

Accepted design areas:

- project scope and non-goals;
- object model;
- workflow semantics;
- artifact/provenance model;
- status/restart/error model;
- backend boundary model;
- alpha scope;
- dependency stance;
- testing strategy;
- documentation strategy;
- architecture v0.1;
- branch, merge, and AI Git-operation governance;
- explicit direct-to-`dev` mode for private solo pre-alpha tasks;
- active versus historical context lifecycle;
- Pydantic v2 for backend-neutral core record validation/serialization;
- PyYAML for workflow config loading;
- standard-library `csv` for alpha systems table loading;
- config-layer validation as structural/input validation, not chemistry or
  backend-capability validation;
- filesystem RunStore foundation with top-level manifests and JSONL registries;
- runs as concrete storage/execution instances distinct from workflow IDs;
- same-directory atomic writes for JSON/JSONL storage files;
- initial StageKind vocabulary for alpha workflow stages;
- declarative BackendOperation contracts and registry-based backend capability
  validation;
- declarative fake backend operation contracts without execution behavior;
- in-memory workflow planning with backend-resolved stages;
- coarse upstream ProductType availability validation before stage-level and
  product-instance dependency resolution;
- stage-level dependency resolution with explicit strict and pipeline policies;
- order-insensitive explicit product-contract validation with effective-contract
  normalization to backend-operation order;
- required backend-operation target-scope declarations before job expansion;
- backend-operation product-output specs with output scope and multiplicity;
- separation of workflow dependency semantics, job readiness, and scheduler
  traversal policy;
- stage-barrier traversal as the first alpha traversal policy to implement;
- system-major traversal as a planned compatible traversal policy for end-alpha
  stretch or early post-alpha work;
- local-per-system conformer enumeration with globally unambiguous registry
  identities;
- traversal-neutral target catalog over entries, systems, and conformers;
- target-aware product availability lookup over known product records and a
  target catalog;
- input-readiness frontier over workflow dependencies, current targets, and
  product availability.

## Implementation state

The project-control governance layer is accepted and should be treated as active
context.

TASK-001 provides the minimal package skeleton:

- `README.md`;
- `.gitignore`;
- `pyproject.toml`;
- `src/molsemble/__init__.py`;
- `tests/test_import.py`;
- `examples/README.md`;
- pytest configuration;
- Ruff configuration.

TASK-002 adds the first backend-neutral core layer:

- `src/molsemble/core/ids.py`;
- `src/molsemble/core/statuses.py`;
- `src/molsemble/core/products.py`;
- `src/molsemble/core/models.py`;
- `src/molsemble/core/validation_records.py`;
- `src/molsemble/core/fingerprints.py`;
- core record/vocabulary/fingerprint/import-isolation tests;
- Pydantic v2 as a runtime dependency.

TASK-003 adds the first config-loading layer:

- `src/molsemble/config/errors.py`;
- `src/molsemble/config/models.py`;
- `src/molsemble/config/loaders.py`;
- YAML workflow config loading through PyYAML;
- CSV/TSV systems table loading through standard-library `csv`;
- conversion from workflow config to `WorkflowRecord` and `StageRecord`;
- conversion from systems tables to `EntryRecord` and `SystemRecord`;
- config import-isolation and validation tests;
- PyYAML as a runtime dependency.

TASK-004 adds the first filesystem storage foundation:

- `src/molsemble/storage/errors.py`;
- `src/molsemble/storage/atomic.py`;
- `src/molsemble/storage/checksums.py`;
- `src/molsemble/storage/manifests.py`;
- `src/molsemble/storage/registry.py`;
- `src/molsemble/storage/run_store.py`;
- `RunStore.create(...)` and `RunStore.open(...)`;
- `run.json`, `workflow.json`, and `status.json` manifests;
- global `registry/*.jsonl` files for known core/storage record types;
- registry type and primary-ID validation;
- atomic text/JSON/JSONL writes;
- SHA-256 file checksum helper;
- storage import-isolation and registry/run-store tests.

TASK-005 adds the first backend operation contract foundation:

- `src/molsemble/workflow/stage_kinds.py`;
- `src/molsemble/backends/base.py`;
- `src/molsemble/backends/registry.py`;
- `src/molsemble/backends/fake/__init__.py`;
- `StageKind` values for conformer generation, geometry optimization, and
  single-point calculation;
- declarative `BackendOperation` contracts;
- in-memory `BackendOperationRegistry` with duplicate detection, lookup,
  StageKind filtering, and StageRecord validation;
- declarative fake backend operation contracts for `fake.generate_conformers`,
  `fake.optimize`, and `fake.single_point`;
- backend/workflow import-isolation and registry/contract tests.

TASK-006 adds the first workflow planning skeleton:

- `src/molsemble/workflow/errors.py`;
- `src/molsemble/workflow/planner.py`;
- `WorkflowPlanningError`;
- behavior-light immutable `ResolvedStage` records;
- immutable `WorkflowPlan` records;
- `build_workflow_plan(...)` for resolving WorkflowRecord/StageRecord inputs
  against a `BackendOperationRegistry`;
- canonical stage ordering by `StageRecord.index`;
- workflow/stage identity and index validation;
- backend operation compatibility validation through the registry;
- effective consumes/produces contract resolution;
- coarse upstream ProductType availability validation;
- workflow planner and import-isolation tests.

TASK-007 adds stage-level dependency resolution policies:

- `src/molsemble/workflow/dependencies.py`;
- `DependencyResolutionMode` with `STRICT` and `PIPELINE` policies;
- behavior-light immutable `StageDependency` records;
- immutable `WorkflowDependencyPlan` records;
- `resolve_stage_dependencies(...)` for resolving stage-level ProductType
  dependencies from a `WorkflowPlan`;
- strict dependency inference when exactly one earlier producer exists;
- pipeline/latest-earlier-producer inference with candidate producer recording;
- missing-producer and ambiguous-producer validation;
- order-insensitive explicit stage product-contract validation;
- effective product-contract normalization to backend-operation order;
- dependency-resolution, product-contract, and import-isolation tests.

TASK-008 adds backend operation target-scope declarations:

- required `target_scope` field on `BackendOperation`;
- target scope uses the existing `ProductScope` vocabulary;
- fake conformer generation declared as system-targeted;
- fake optimization and fake single-point calculation declared as
  conformer-targeted;
- target-scope validation and fake/planner regression tests.

TASK-009 adds backend operation product-output declarations:

- `ProductOutputSpec` records with product type, output scope, and output
  multiplicity;
- `OutputMultiplicity` vocabulary with `one` and `one_or_more`;
- `BackendOperation.outputs` as the canonical output contract;
- `BackendOperation.produces` as a derived ProductType tuple for stage planning
  and registry compatibility;
- fake backend output scopes and multiplicities for conformer generation,
  optimization, and single-point operations;
- output-spec validation and registry/planner compatibility tests.

TASK-010 is a docs-only architecture/planning refinement. It records that
workflow dependency semantics, target/job readiness, and scheduler traversal are
separate concerns; alpha may implement `stage_barrier` traversal first while the
architecture remains compatible with later `system_major` traversal. It also
records that conformer enumeration is conceptually local to each system while
registry identities remain globally unambiguous within a run.

TASK-011 adds the traversal-neutral target catalog:

- `src/molsemble/workflow/targets.py`;
- behavior-light immutable `ExecutionTarget` records;
- immutable `TargetCatalog` records;
- `build_target_catalog(...)` for known Entry/System/Conformer records;
- scope, entry, and system grouping queries;
- validation for duplicate IDs, missing parent records, conformer/parent entry
  mismatches, unsupported target scopes, and invalid target context;
- workflow target-catalog and import-isolation tests.

TASK-012 adds product-instance availability lookup:

- `src/molsemble/workflow/availability.py`;
- immutable `ProductAvailabilityIndex` records over known products and a
  `TargetCatalog`;
- `build_product_availability_index(...)` for in-memory product snapshots;
- exact target-aware availability lookup for entry-, system-, and
  conformer-scoped products;
- lookup by `ExecutionTarget` or by target scope/ID;
- optional ProductType and producer-stage filters;
- boolean availability checks;
- validation for duplicate product IDs, missing available-product context,
  unknown catalog targets, and context mismatches;
- explicit non-participation of unsupported product scopes such as job-scoped
  raw output bundles;
- workflow availability and import-isolation tests.

TASK-013 adds the job readiness/frontier model:

- `src/molsemble/workflow/readiness.py`;
- immutable `InputProductRequirement` records for one consumed ProductType and
  selected producer stage;
- immutable `StageTargetReadiness` records for one stage-target pair;
- immutable `WorkflowReadinessFrontier` records over a `WorkflowDependencyPlan`
  and `ProductAvailabilityIndex`;
- `build_workflow_readiness_frontier(...)` for all current stage-target pairs;
- no-input stage-target readiness;
- input-readiness calculation for consuming stages using exact target-aware
  product availability and the selected producer stage from dependency
  resolution;
- ready/blocked, stage, and target query helpers;
- validation and import-isolation tests.

The package still has no chemistry workflow execution. It does not implement
executable fake backend behavior, RDKit backend, ORCA backend, real CLI behavior,
job expansion, `JobRecord` creation from readiness records, attempt directories,
artifact/product registration during execution, restart/resume policy, explicit
dependency selectors, exact product-instance dependency resolution, input-product
choice among multiple matches, output/reuse suppression, executor traversal, or
exports.

Validation results for TASK-013 in the assistant environment:

```bash
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest tests/workflow -q
PYTHONPATH=src python -m compileall -q src tests
```

These commands passed with `165 passed`, `75 passed` for workflow tests, and
successful bytecode compilation.
`python -m ruff check src tests` could not be run in the assistant container
because Ruff was not installed there. `python -m pip check` reported an
unrelated global MoviePy/Pillow conflict in the assistant container. Run the
full standard validation locally before release-oriented work.

## Current focus

TASK-013 is complete and accepted for the current direct-to-`dev` private
pre-alpha workflow. The next implementation task should add initial job expansion
from ready stage-target pairs rather than storage-backed execution or fake backend
runtime behavior.

## Next planned work

1. Commit or amend the completed TASK-013 readiness-frontier task on `dev` if not
   already done.
2. Start TASK-014 as a code task for initial job expansion over ready
   stage-target pairs, without storage-backed job registration, attempt
   directories, executor traversal, fake backend execution, product/artifact
   registration, or restart/reuse logic.

## Known blockers

None for TASK-013 job readiness/frontier modeling.

## Important alpha requirements

- Python 3.11 or newer.
- Pydantic v2 is the accepted core record validation/serialization dependency.
- PyYAML is the accepted workflow config loading dependency.
- Systems CSV/TSV loading uses the standard-library `csv` module in alpha;
  pandas remains deferred until table/export functionality justifies it.
- RDKit is the standard alpha chemistry dependency by first alpha release, but
  should not be added or imported before the RDKit/config/backend phase that
  requires it.
- Importing `molsemble` must not import RDKit, Pydantic, PyYAML, or backend
  modules.
- Importing `molsemble.core` may import Pydantic, but must not import RDKit,
  PyYAML, or backend modules.
- Importing `molsemble.config` may import Pydantic and PyYAML, but must not
  import RDKit or backend modules.
- Importing `molsemble.workflow` may import only lightweight workflow vocabulary
  and must not import RDKit, backend implementations, storage, or config.
- Importing `molsemble.workflow.planner` may import backend contract/registry
  classes, but must not import runtime-heavy backend implementations, config,
  storage, YAML, RDKit, or ORCA-specific modules.
- Importing `molsemble.workflow.dependencies` may import workflow planner models,
  but must not import runtime-heavy backend implementations, config, storage,
  YAML, RDKit, or ORCA-specific modules.
- Importing `molsemble.workflow.targets` may import backend-neutral core records,
  product vocabulary, and workflow errors, but must not import backend
  implementations, config, storage, YAML, RDKit, ORCA-specific modules, or CLI
  code.
- Importing `molsemble.workflow.availability` may import backend-neutral product
  records, product/status vocabulary, workflow errors, and target-catalog
  records, but must not import backend implementations, config, storage, YAML,
  RDKit, ORCA-specific modules, or CLI code.
- Importing `molsemble.workflow.readiness` may import workflow dependency plans,
  planner records, target-catalog records, product availability indexes,
  backend-neutral product records/vocabulary, and workflow errors, but must not
  import runtime-heavy backend implementations, config, storage, YAML, RDKit,
  ORCA-specific modules, or CLI code.
- Future `molsemble.workflow.traversal` modules should remain traversal/execution
  planning helpers and must not import runtime-heavy backend implementations,
  config, storage, YAML, RDKit, or ORCA-specific modules unless a later task
  explicitly changes that boundary.
- Importing `molsemble.storage` may import Pydantic-backed core/storage records,
  but must not import PyYAML, `molsemble.config`, RDKit, or backend modules.
- Importing `molsemble.backends` may import backend contract and registry code,
  but must not import RDKit, ORCA-specific modules, config, storage, or YAML.
- `StageKind` currently accepts only `conformer_generation`,
  `geometry_optimization`, and `single_point_calculation`.
- New StageKinds require design review because they may change planning,
  expansion, and dependency semantics.
- `BackendOperation` is declarative and must not execute jobs or own workflow
  policy.
- `BackendOperation.target_scope` is required and declares the record/object
  scope targeted by one future logical job.
- `BackendOperation.outputs` is the canonical product-output contract; each
  `ProductOutputSpec` declares ProductType, output ProductScope, and
  `OutputMultiplicity`.
- `BackendOperation.produces` is derived from output specs and exists for
  StageRecord compatibility and stage-level planning.
- `BackendOperationRegistry.validate_stage(...)` validates known
  backend/operation/kind consistency and explicit product-contract consistency;
  it is not a workflow planner.
- Explicit stage product contracts are compared as semantic sets; duplicate
  explicit product entries are invalid and effective contracts are normalized to
  backend-operation order.
- Fake backend operations currently declare capabilities, target scopes, and
  product-output specs only; fake execution, failure simulation, and restart
  tests remain future work.
- `build_workflow_plan(...)` creates an in-memory resolved plan and must not
  mutate storage, create jobs or attempts, or execute backends.
- `ResolvedStage` is a behavior-light data container that stores the original
  StageRecord, matched BackendOperation, and effective ProductType contracts.
- `StageRecord.index` defines canonical top-level stage order, not a full
  dependency graph.
- `resolve_stage_dependencies(...)` resolves stage-level dependencies from a
  `WorkflowPlan` but does not resolve exact product instances.
- `DependencyResolutionMode.STRICT` requires exactly one earlier producer for a
  consumed ProductType.
- `DependencyResolutionMode.PIPELINE` treats canonical stage order as a linear
  refinement pipeline, selects the latest earlier producer, and records all
  candidate producer stages for inspection.
- Stage order, stage-level dependency resolution, target/job readiness, and
  scheduler traversal policy are separate concerns.
- The first alpha executor may implement only `stage_barrier` traversal, but
  scheduler traversal must remain a policy over ready work, not a storage,
  backend-contract, or product-identity assumption.
- `system_major` traversal is planned as an end-alpha stretch or early
  post-alpha-compatible execution policy.
- Conformer enumeration is conceptually local per system, but registry
  conformer IDs and job target IDs must remain globally unambiguous within a
  run. Path-local conformer names and remote job-name slugs are not identity.
- `ProductAvailabilityIndex` is an in-memory query view over known products and a
  `TargetCatalog`; it does not read storage, select exact dependencies, compute
  readiness, create jobs, register products, or execute backends.
- Product availability lookup is exact by entry/system/conformer target scope and
  treats only `ProductStatus.AVAILABLE` as available.
- Unsupported product scopes such as job-scoped raw output bundles do not
  participate in target-aware availability lookup.
- `WorkflowReadinessFrontier` is an input-readiness snapshot over a
  `WorkflowDependencyPlan` and a `ProductAvailabilityIndex`; it does not create
  jobs, choose exact inputs among multiple matching products, decide reuse/output
  suppression, mutate storage, execute backends, or choose scheduler traversal.
- Explicit YAML dependency selectors and fan-out/product-selector semantics
  remain future work.
- `RunStore` is a storage facade for one run directory, not a workflow runner.
- `run_id` identifies one concrete run directory/execution instance and is
  separate from local `workflow_id`.
- Restart/resume should later reopen the same run directory. Retried jobs should
  create additional attempts inside the same run, not silently create a new run.
- TASK-004 storage creates top-level manifests and global JSONL registries only;
  nested attempt directories and restart policy are still unimplemented.
- Config loading validates user input shape and simple data semantics. Chemical
  parseability of SMILES belongs to the RDKit backend or an explicit RDKit
  preflight operation, not to generic config loading.
- `workflow_id` and `stage_id` are local provenance anchors, not global run
  identities. Workflow IDs may be omitted and default to `workflow_001`; omitted
  stage IDs are generated deterministically from stage order.
- `entry_id` and `system_id` are required explicitly in alpha systems tables;
  automatic generation is deferred until a deliberate ID policy exists.
- Restart/resume after interruption or partial failure is mandatory in alpha,
  but is not implemented yet.
- Alpha run directories assume one writer process at a time.
- Task work normally starts from `dev` and uses task-scoped branches, unless
  the user explicitly chooses direct-to-`dev` mode for private solo work.
- AI agents must not perform Git history, publication, or branch-promotion
  operations without explicit user command.
- Historical task/session/decision/ADR context is not default implementation
  context.

## Important alpha exclusions

The first alpha excludes:

- SDF input;
- general XYZ/OpenXYZ input;
- xTB;
- Multiwfn;
- ORCA frequencies;
- `.orcacosmo`;
- Gaussian, Psi4, PySCF;
- native Slurm;
- database storage;
- dedicated molsemble-level pruning;
- connectivity/stereochemistry validation;
- derived/follow-up runs as a user-facing feature.
