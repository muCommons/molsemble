# molsemble Backlog

This backlog summarizes planned work. Detailed implementation work should be specified in task files under `planning/tasks/`.

## Alpha roadmap

### Phase 0 - Project-control setup and package skeleton

- Integrate or verify project-control files.
- Finalize branch, merge, AI Git-operation, project-control update, and context-lifecycle policies.
- Create `src/` package skeleton.
- Add `pyproject.toml` with Python 3.11+ metadata.
- Add `README.md` and license files.
- Add `tests/` and `examples/` directories.
- Configure pytest and Ruff.
- Ensure core package import does not import RDKit or ORCA-specific modules.

### Phase 1 - Core records and shared vocabulary

- EntryRecord, SystemRecord, ConformerRecord.
- WorkflowRecord, StageRecord, JobRecord, AttemptRecord.
- ProductRecord, ArtifactRecord, ValidationRecord.
- Status enums and failure categories.
- Product and artifact vocabulary.
- ID helpers.
- Fingerprint helpers.

### Phase 2 - Config loading - completed in TASK-003

- YAML workflow config loader implemented with PyYAML.
- CSV/TSV systems table loader implemented with standard-library `csv`.
- Validation for required alpha fields implemented.
- No RDKit-dependent parsing in the generic config layer.
- Rejection of malformed/unsupported alpha input shapes implemented.
- Pandas remains deferred; standard-library CSV/TSV loading is sufficient for
  the current alpha systems-table loader.

### Phase 3 - RunStore and registries - partially completed in TASK-004

Completed in TASK-004:

- `molsemble.storage` package foundation.
- `RunStore.create(...)` and `RunStore.open(...)` for basic run directories.
- `run.json`, `workflow.json`, and `status.json` manifests.
- Global `registry/*.jsonl` files for entries, systems, conformers, stages,
  jobs, attempts, products, artifacts, and validations.
- Registry type validation and primary-ID uniqueness checks.
- Same-directory atomic text/JSON/JSONL writes.
- SHA-256 file checksum helper.
- Single-writer run-directory assumption preserved.

Remaining Phase 3/storage work:

- Local job/attempt manifests.
- Nested entity/job/attempt directory layout.
- Artifact and product registration semantics.
- Incomplete/interrupted attempt-state recording.
- Copying or preserving original input files.
- Restart/reuse policy integration with the future workflow layer.

### Phase 4 - Backend operation contract and fake backend - partially completed in TASK-005, TASK-008, and TASK-009

Completed in TASK-005:

- Initial `StageKind` vocabulary:
  `conformer_generation`, `geometry_optimization`, and
  `single_point_calculation`.
- Declarative `BackendOperation` contract.
- `BackendOperationRegistry` for operation registration, lookup, filtering, and
  StageRecord validation.
- Declarative fake backend operation contracts for conformer generation,
  optimization, and single-point calculation.

Completed in TASK-008:

- Required `BackendOperation.target_scope` using the shared `ProductScope`
  vocabulary.
- Fake conformer generation declared as system-targeted.
- Fake optimization and single-point calculation declared as conformer-targeted.

Completed in TASK-009:

- `ProductOutputSpec` records for backend operation outputs.
- `OutputMultiplicity` vocabulary with `one` and `one_or_more`.
- `BackendOperation.outputs` as the canonical product-output contract.
- `BackendOperation.produces` as a derived ProductType view for stage planning.
- Fake backend output scopes and multiplicities for conformer generation,
  optimization, and single-point operations.

Remaining Phase 4/backend-contract work:

- Executable fake conformer generation.
- Executable fake optimization.
- Executable fake property calculation.
- Fake failure/partial-success behavior.
- Backend status/error mapping during execution.

### Phase 5 - Workflow planner, executor, traversal, and restart/reuse logic - partially completed in TASK-006, TASK-007, TASK-010, TASK-011, TASK-012, and TASK-013

Completed in TASK-006:

- Workflow planning error type.
- `ResolvedStage` as a behavior-light resolved stage container.
- `WorkflowPlan` as an in-memory resolved workflow snapshot.
- `build_workflow_plan(...)` for resolving WorkflowRecord/StageRecord inputs
  against `BackendOperationRegistry` declarations.
- Canonical stage ordering by `StageRecord.index`.
- Workflow/stage identity and index validation.
- Effective consumes/produces contract resolution.
- Coarse upstream ProductType availability validation.

Completed in TASK-007:

- `DependencyResolutionMode` with `STRICT` and `PIPELINE` policies.
- Behavior-light immutable `StageDependency` records.
- Immutable `WorkflowDependencyPlan` records.
- `resolve_stage_dependencies(...)` for stage-level ProductType dependency
  resolution.
- Strict unique-producer dependency inference.
- Pipeline/latest-previous-producer dependency inference with candidate producer
  recording.
- Order-insensitive explicit stage product-contract comparison.
- Effective product-contract normalization to backend-operation order.

Completed in TASK-010:

- Accepted separation of workflow dependency semantics, job readiness, and
  scheduler traversal policy.
- Accepted `stage_barrier` as the first alpha traversal policy to implement.
- Planned `system_major` as a compatible traversal policy for end-alpha stretch
  or early post-alpha work.
- Deferred entry-major traversal until entry-level execution semantics justify
  it.
- Accepted local-per-system conformer enumeration with globally unambiguous
  registry identities.
- Refined Phase 5 task sequence so target catalogs, readiness, and traversal
  policy are explicit before executor implementation.

Completed in TASK-011:

- `ExecutionTarget` records for entry, system, and conformer targets.
- `TargetCatalog` as a traversal-neutral query view over currently known
  targets.
- `build_target_catalog(...)` for Entry/System/Conformer records.
- Grouping queries by target scope, entry ID, and system ID.
- Validation for duplicate IDs, missing parent records, conformer/parent entry
  mismatches, unsupported target scopes, and invalid target context.

Completed in TASK-012:

- `ProductAvailabilityIndex` as a traversal-neutral query view over known
  products and a `TargetCatalog`.
- `build_product_availability_index(...)` for in-memory product snapshots.
- Exact target-aware availability lookup for entry-, system-, and
  conformer-scoped products.
- Product availability filters by ProductType and producer stage ID.
- Validation for duplicate product IDs, missing available-product target context,
  unknown catalog targets, and context mismatches.
- Explicit exclusion of unsupported scopes such as job-scoped raw output bundles
  from target-aware availability lookup.

Completed in TASK-013:

- `InputProductRequirement` records for selected producer-stage input
  requirements.
- `StageTargetReadiness` records for input-readiness of one stage-target pair.
- `WorkflowReadinessFrontier` as an input-readiness snapshot over a
  `WorkflowDependencyPlan` and `ProductAvailabilityIndex`.
- `build_workflow_readiness_frontier(...)` for all current stage-target pairs.
- Ready/blocked stage-target queries and stage/target lookup helpers.
- Input-readiness calculation using selected producer stages from strict or
  pipeline dependency resolution and exact target-aware product availability.
- Explicit separation from job expansion, product-instance choice,
  output/reuse suppression, storage mutation, backend execution, and traversal.

Remaining Phase 5/workflow execution work, in preferred order:

1. Initial job expansion for currently ready stage-target pairs.
2. Storage-backed job registration and deterministic job/path naming.
3. Attempt context, attempt manifests, and attempt directory creation.
4. Executable fake conformer generation, optimization, and single-point
   operations.
5. Product and artifact registration from fake attempts.
6. Executor loop with `stage_barrier` traversal as the first implemented policy.
7. Restart/reuse/invalidation foundation independent of traversal policy.
8. Fake failure and partial-success resume tests.
9. `system_major` traversal policy as an end-alpha stretch task or first
   execution-polish task after alpha.

Remaining additional workflow semantics:

- Explicit stage-reference or product-selector semantics, if needed.
- Exact product-instance dependency resolution for branching/fan-out workflows.
- Fan-out workflow examples and tests.
- Ctrl+C/interruption-safe resume semantics.

### Phase 6 - Internal import/export/report operations

- CSV + SMILES input import operation.
- Computational-result export table.
- Provenance sidecar export.
- Run summary report.
- Failed jobs report.

### Phase 7 - RDKit backend

- Add RDKit as standard alpha chemistry dependency if not already added.
- Guarded/localized RDKit imports.
- RDKit SMILES parsing.
- ETKDG conformer generation.
- Geometry products.
- Generation summary artifacts.

### Phase 8 - ORCA parser fixtures and input writer

- ORCA input writer.
- Minimal native ORCA parser.
- Parser fixtures for success/failure cases.
- Artifact expectation checks.

### Phase 9 - ORCA execution backend

- Local subprocess execution.
- ORCA executable/wrapper support.
- ORCA opt operation.
- ORCA SP operation implementing `single_point_calculation`.
- GBW preservation.
- Molden generation when requested, including confirmed ORCA utility path/behavior.
- Optional external ORCA tests.

### Phase 10 - Alpha examples and documentation

- Basic RDKit -> ORCA example.
- ORCA fan-out example.
- Fake backend restart example.
- README and initial docs.
- Clear warning that alpha exports are computational-product/provenance exports, not descriptor-rich Multiwfn-style exports yet.

### Phase 11 - Alpha hardening

- CLI polish.
- Error-message hardening.
- Restart/resume edge cases.
- Export column stabilization.
- Documentation review.
- Test coverage review.

## Early post-alpha

- xTB backend.
- Basic conformer selection/pruning.
- Minimal Multiwfn wrapper.
- ORCA frequencies.
- `.orcacosmo` generation.
- SDF input.
- OpenXYZ input after OpenXYZ spec work.

## Later extensions

- CREST.
- Gaussian.
- Psi4.
- PySCF.
- Derived/follow-up runs as user-facing feature.
- Database/DuckDB/SQLite indexing.
- Native Slurm executor.
- Advanced validation.
- Tautomer/stereomer/protonation generation.
- Metal-complex stereochemistry tools.

## Explicitly deferred

- Reaction networks.
- Transition-state search.
- Automatic spin-state discovery.
- Full COSMO-RS implementation.
- GUI.
- Arbitrary legacy QC-output folder import as a core feature.
