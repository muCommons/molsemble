# molsemble Design

This document records the accepted design semantics for molsemble. It describes what the system means and how it should behave conceptually. It is not an implementation plan.

## 1. Scope boundaries

molsemble is a package for explicit, restartable molecular ensemble workflows that preserve computational artifacts and export structured computational-result and provenance data, with descriptor-rich ML-oriented exports added as postprocessing backends mature.

It should remain focused on molecular/conformer workflows, QChem artifact generation, descriptor extraction, provenance, and restartability.

It should not become a general workflow server, native HPC scheduler, arbitrary legacy-output parser, reaction-network platform, or database-first QC archive.

## 2. Core object model

The accepted conceptual model is:

```text
Entry -> System -> Conformer
Workflow -> Stage -> Job -> Attempt
Attempt/Job -> Products -> Artifacts
```

This diagram is intentionally not a strict ownership tree. Scientific scope objects (`Entry`, `System`, `Conformer`) and execution objects (`Workflow`, `Stage`, `Job`, `Attempt`) cross-reference each other through manifests. Products are semantic records produced by jobs, attempts, parsers, converters, or internal operations and backed by artifacts.

This hierarchy is a mental model, not a rigid storage rule. Some products are system-level, ensemble-level, job-level, run-level, or export-level rather than conformer-level.

Additional concepts include:

- Workflow
- Stage
- StageKind
- Backend
- BackendOperation
- Descriptor
- ValidationRecord
- Status
- Ensemble
- Derived/follow-up run

### Entry

An Entry is a user-facing dataset/input grouping object. It can represent a molecule name, a dataset row, a complex identifier, or another user-defined grouping.

An Entry may contain one or more Systems.

Use `Entry`, not `ChemicalEntry`, to avoid overcommitting the concept to one chemical interpretation.

### System

A System is a concrete computational chemical state. It includes:

- atom identities or molecular representation;
- total charge;
- multiplicity;
- optional molecular graph;
- optional stereochemistry;
- variant annotations;
- derivation links.

Charge and multiplicity live together at the System level because they jointly define the electronic calculation target.

Different spin states, protonation states, tautomeric forms, stereomeric forms, or user-defined variants should normally become separate Systems under the same Entry.

molsemble does not automatically decide the chemically correct spin state, protonation state, tautomer, stereomer, or coordination state.

### Conformer

A Conformer is a track, not just one coordinate file.

One conformer may have multiple geometry products, for example:

- RDKit-generated geometry;
- xTB-optimized geometry;
- ORCA-optimized geometry.

The conformer identity persists across the workflow. Geometry is a Product, not a mutation of the Conformer.

Conformer enumeration is conceptually local to the parent System. Human-facing
path segments may use local labels such as `conf_0004` under one system, and
remote-server job names may combine parent context such as
`entry_000001__system_000002__conf_0004`. Registry identities must still remain
globally unambiguous: `ConformerRecord.conformer_id`, `JobRecord.target_id`, and
product provenance should not depend on path-local names alone. Paths and remote
job-name slugs are locations or labels, not identity.

### Job and Attempt

A Job is the logical execution/restart unit.

An Attempt is one actual try to execute a Job. Reruns create new attempts, such as `attempt_002`, instead of overwriting `attempt_001`.

Failed attempts should remain inspectable because failed QChem jobs often contain diagnostic information.

Job identity and reuse must include the target entity, stage context, backend operation, relevant settings fingerprint, input product fingerprints, and required artifact/status checks. Reusing a job only because the conformer ID and operation name match is unsafe.

### Product

A Product is a typed semantic result produced by a Job, Attempt, parser, converter, or internal operation.

Examples:

- geometry;
- energy;
- raw output bundle;
- GBW file;
- Molden file;
- electronic-structure artifact bundle;
- frequencies;
- atomic charges;
- QTAIM descriptors;
- `.orcacosmo` file;
- export table.

Products are what stages consume and produce. A Product should not be treated as merely a file path; it carries type, scope, producer, status, method metadata, and provenance. Product records must preserve scope, provenance, method metadata, units when relevant, and artifact references. Do not over-normalize chemically distinct products into metadata-free arrays.

### Artifact

An Artifact is a physical file or stored record backing a Product.

Examples:

- `job.inp`;
- `job.out`;
- `job.gbw`;
- `job.molden.input`;
- `optimized_geometry.xyz`;
- `energy.json`;
- `stdout.txt`;
- `stderr.txt`.

Products are semantic. Artifacts are physical.

## 3. Workflow semantics

molsemble workflows are explicit, stage-driven, and product-aware.

Users define explicit stages and product dependencies. molsemble should not infer a complete scientific workflow from a requested final descriptor.

Workflows may branch. For example, one optimized geometry product may feed several downstream single-point calculation stages.

The execution plan may be DAG-like internally, but the DAG is derived from explicit user-defined stages and product dependencies.

Active workflow snapshots should not be mutated in place during execution. Restart/resume means continuing the same run after interruption or partial failure. A derived/follow-up run means a new run consumes products from an earlier run; that is post-alpha as a user-facing feature.

For alpha, product dependencies should only refer to earlier stages or declared workflow inputs. Cyclic dependencies are invalid.

The first workflow-planning implementation resolves a workflow into an in-memory
`WorkflowPlan`. It validates StageRecord identity and ordering, resolves each
stage against the backend operation registry, and creates behavior-light
`ResolvedStage` records containing the original stage, matched backend operation,
and effective consumed/produced ProductTypes. This is a validation/resolution
step, not execution.

`StageRecord.index` defines canonical top-level workflow order. It is not a full
DAG and does not by itself select exact upstream producer products. This keeps
stage ordering deterministic while leaving precise fan-out, explicit selector,
and product-instance semantics for later work.

The planner performs a coarse upstream ProductType availability check: a stage
may consume a ProductType only if an earlier resolved stage produces that
ProductType. Exact stage-level producer selection is handled by a separate
workflow dependency-resolution layer.

The dependency-resolution layer resolves stage-level dependencies from a
`WorkflowPlan`. `STRICT` mode infers a dependency only when exactly one earlier
stage produces the consumed ProductType. `PIPELINE` mode treats the canonical
stage list as a linear refinement pipeline and selects the latest earlier
producer. Both modes create behavior-light `StageDependency` records. Pipeline
resolution preserves all candidate producer stages for auditability. This layer
selects producer stages, not exact product instances or job/conformer-level
products.

Explicit YAML dependency selectors, product-instance dependency resolution, and
fan-out selector semantics remain future work.

Workflow dependency semantics, job readiness, and scheduler traversal are
separate concepts. Workflow dependency semantics describe which stages and
ProductTypes can depend on one another. Job readiness asks whether a specific
stage can run on a specific target with the required input products currently
available. Scheduler traversal chooses which ready work to run next. Changing the
traversal policy must not change product identity, backend-operation contracts,
or restart/reuse validity.

The workflow layer includes a traversal-neutral target catalog over currently
known entries, systems, and conformers. `ExecutionTarget` records carry scope,
target ID, and resolved entry/system/conformer context. `TargetCatalog` supports
queries by scope, entry, and system so future schedulers can use the same target
view for stage-barrier and system-major traversal. The catalog is a snapshot-like
query view; it does not create jobs, mutate storage, execute backends, or decide
whether required input products are available.

The workflow layer also includes an in-memory product-availability index over
known `ProductRecord` instances and a `TargetCatalog`. `ProductAvailabilityIndex`
answers exact availability questions for entry-, system-, and conformer-scoped
targets and can filter matching products by `ProductType` and producer stage ID.
Only products with `ProductStatus.AVAILABLE` count as available for this layer.
Unsupported scopes such as job-scoped raw output bundles do not participate in
this target-aware lookup. This is not exact dependency selection, readiness
calculation, storage reading, product registration, or executor traversal.

The workflow layer also includes an input-readiness frontier over a
`WorkflowDependencyPlan` and `ProductAvailabilityIndex`.
`WorkflowReadinessFrontier` contains `StageTargetReadiness` records for current
stage-target pairs and `InputProductRequirement` records for consumed input
ProductTypes. It answers whether each stage-target pair has all required input
products available, using the producer stage selected by dependency resolution.
It is not job expansion, job identity, product-instance choice, output/reuse
suppression, storage mutation, backend execution, or scheduler traversal.

The first alpha may implement only a simple stage-barrier traversal policy:
finish ready work for one stage across the available dataset before moving to
the next stage. The architecture must nevertheless remain compatible with a
system-major traversal policy, where one system is advanced through as much of
the workflow as possible before moving to another system. Entry-major traversal
is deferred until entry-level execution semantics are needed, because System is
the cleaner computational unit for the alpha chemistry workflow.

## 4. StageKind / Backend / BackendOperation

A StageKind is an abstract workflow operation type. A BackendOperation is a concrete implementation of a StageKind by a Backend.

Example:

```text
StageKind: geometry_optimization
  BackendOperation: rdkit_mmff_optimization
  BackendOperation: xtb_opt
  BackendOperation: orca_opt
  BackendOperation: gaussian_opt
  BackendOperation: pyscf_opt
```

User-facing stages should be conceptually represented by:

```text
kind: geometry_optimization
backend: orca
operation: opt
```

Same StageKind does not imply scientific equivalence. xTB and ORCA may both implement geometry optimization, but their Products must preserve backend, method, settings, and provenance.

The initial implemented StageKind vocabulary is intentionally narrow:

- `conformer_generation`
- `geometry_optimization`
- `single_point_calculation`

Alpha uses `single_point_calculation` for ORCA SP-style electronic-structure calculations from an existing geometry. That stage kind can produce energy and electronic-structure artifacts such as GBW and Molden files. It should not be called `wavefunction_generation` in alpha because the stage is broader than generating a `.wfn`-style file.

A BackendOperation contract is declarative. It records capability information
such as backend name, backend-local operation name, StageKind, logical job
target scope, consumed Product types, product output specs, expected Artifact
types, and setting-name categories. It is not an executor and should not create
files, run programs, expand jobs, or decide global workflow policy.

`target_scope` is required on a BackendOperation and uses the shared
`ProductScope` vocabulary. It describes the scope of the record/object targeted
by one future logical job of that operation. Target scope belongs to the backend
operation contract rather than to StageKind globally: for example, fake conformer
generation targets systems, while fake optimization and fake single-point
calculation target conformers.

Product outputs are declared by `ProductOutputSpec` records. Each output spec
contains a `ProductType`, output `ProductScope`, and `OutputMultiplicity`. The
initial multiplicity vocabulary is deliberately small: `one` and `one_or_more`.
`BackendOperation.outputs` is the canonical product-output contract, while
`BackendOperation.produces` is only a derived ProductType tuple used for
StageRecord compatibility and stage-level planning.

A backend operation registry may validate that a StageRecord refers to a known
backend operation with a matching StageKind. If a stage explicitly declares
`consumes` or `produces`, those product contracts must agree with the registered
operation. Stage-level `produces` values are compared to the ProductType view
derived from backend output specs. Explicit product contracts are semantic sets: user order does not
carry meaning, duplicate entries are invalid, and effective contracts are
normalized to the registered backend operation's declared order. Empty stage
product tuples may be used as an omitted contract at this layer. The workflow
planner fills omitted product contracts from the registered operation while
preserving explicit valid contracts in backend-operation order.

## 5. Workflow configuration semantics

User-facing workflow configuration should use YAML. Systems tables should use CSV/TSV.

JSON and JSONL are internal manifest/registry formats, not the normal human-authored interface.

Alpha input:

- `workflow.yml`
- `systems.csv` or `systems.tsv`

Alpha does not include presets; presets are post-alpha workflow templates unless a later task explicitly changes this decision.

Workflow IDs and stage IDs are local provenance anchors inside a workflow/run
namespace. A user may omit `workflow_id`, which defaults to `workflow_001`, and
may omit `stage_id`, which is generated deterministically from stage order. A
workflow ID is not a globally unique identity for an executed run directory;
future run storage should introduce separate run identity and record workflow
fingerprints when needed.

Minimal systems table columns:

- `entry_id`
- `system_id`
- `smiles`
- `charge`
- `multiplicity`

`entry_id` and `system_id` are explicit required columns in alpha. Automatic
entry/system ID generation is deferred until a deliberate ID policy exists,
because generated row-number IDs are unstable under table edits and generated
chemistry-derived IDs require chemical normalization decisions outside generic
config loading.

The generic config layer validates shape, required fields, simple scalar types,
duplicate IDs, and known product vocabulary. It does not parse SMILES
chemically, check backend capabilities, or prove that a workflow can run.
Chemical parseability belongs to the RDKit backend or an explicit RDKit
preflight operation. Backend-capability validation belongs to the
workflow/backend layers.

Presets are post-alpha unless a later explicit task changes this. When added, presets should be templates that expand into explicit workflows. Presets are not a separate execution mechanism.

## 6. Input scope

Alpha supports CSV + SMILES input.

SDF is post-alpha.

General XYZ import is excluded from alpha. OpenXYZ should be designed separately before adding structured XYZ support to molsemble.

Future input adapters may support:

- SDF with entry/system/conformer fields;
- OpenXYZ;
- directory of XYZ files;
- directory of multi-structure XYZ files;
- directory of directories of XYZ files.

All input adapters must normalize into Entry, System, Conformer, and Geometry Product records.

## 7. Artifact and provenance semantics

Filesystem run directories are the primary alpha storage layer. Manifests and registries are the source of truth. Exports are user-facing views.

A run is one concrete execution/storage instance of a workflow, normally
represented by one run directory. A run ID identifies this concrete storage
instance and is separate from `workflow_id`. A workflow ID is a local workflow
snapshot anchor, while a workflow fingerprint identifies the normalized workflow
content stored with the run. Restart/resume after interruption should reopen the
same run directory; later retries of a job should add new attempts inside that
same run rather than create a new independent run.

Important rules:

- Raw artifacts are kept by default.
- Parsed products are separate from raw artifacts.
- Exports are not authoritative storage.
- Failed attempts are preserved.
- Paths are locations, not identity.
- Manifests and registries record identity and provenance.
- Run storage has a schema version.
- A run directory is single-writer unless a future concurrency design explicitly says otherwise.

Each Product should be traceable to:

- Entry ID;
- System ID;
- Conformer ID, if applicable;
- Workflow ID;
- Stage ID;
- Job ID;
- Attempt ID;
- Backend;
- BackendOperation;
- settings;
- input product fingerprints;
- artifacts;
- parser version, if relevant;
- molsemble version.

## 8. Storage semantics

Accepted alpha storage direction:

```text
human-readable nested layout
+
global JSONL registries
```

Conceptual layout:

```text
run_001/
  run.json
  workflow.json
  status.json

  inputs/
    original/
    normalized/

  registry/
    entries.jsonl
    systems.jsonl
    conformers.jsonl
    stages.jsonl
    jobs.jsonl
    attempts.jsonl
    products.jsonl
    artifacts.jsonl
    validations.jsonl

  entries/
    entry_000001/
      systems/
        sys_q0_m1/
          conformers/
            conf_0000/
              jobs/
                020_orca_opt/
                  job.json
                  attempt_001/
                    attempt.json
                    inputs/
                    outputs/
                    products/
                    logs/

  exports/
  reports/
```

The exact layout may evolve, but the principles should remain stable.

The initial storage foundation implemented in TASK-004 creates and opens basic
run directories with `run.json`, `workflow.json`, `status.json`, and global
JSONL registries under `registry/`. It does not yet create nested
entry/system/conformer/job/attempt directories, register backend artifacts or
products during execution, or implement restart/reuse policy.

Manifests and registries should be written through same-directory temporary-file
replacement where practical, so a crash during a write normally leaves either
the previous complete file or the new complete file rather than a partially
written JSON/JSONL file.

Alpha run directories are assumed to be single-writer: one molsemble process writes to a run directory at a time. Concurrent writers and database-backed coordination are post-alpha concerns unless explicitly added through a later design decision.

## 9. Status, restart, and error semantics

molsemble uses layered statuses, not a flat success/failure flag.

Important status layers:

- execution status;
- artifact status;
- parse status;
- validation status;
- product status;
- workflow status.

Important distinctions:

- rerun;
- reparse;
- re-export;
- stale;
- invalidated;
- technical failure;
- chemical/scientific validation failure.

Default restart behavior is conservative:

- resume valid completed jobs;
- do not overwrite attempts;
- do not reuse stale or invalidated products;
- preserve failed attempts;
- support partial success where scientifically acceptable.

Restart/resume is mandatory in alpha. If a user interrupts a run and then runs the same command again, molsemble should identify valid completed work, failed/incomplete work, and missing/stale artifacts, then resume safely.

## 10. Backend boundary semantics

All backend operations share the same product/artifact/status contract, but not the same execution mechanics.

Backend categories are design aids:

- Python-library backend: RDKit, PySCF;
- external CLI backend: ORCA, xTB, CREST, Gaussian;
- scripted interactive CLI backend: Multiwfn;
- artifact converter: `.orcacosmo`, GBW-to-Molden, etc.;
- parser component: ORCA parser, xTB parser, etc.;
- internal operation: import, export, validation, report.

Backends own:

- tool-specific input preparation;
- execution;
- artifact discovery;
- completion checks;
- parsing;
- error/status mapping.

The workflow engine owns:

- global workflow planning;
- stage ordering and product dependencies;
- backend capability validation through operation registries;
- product-instance availability lookup;
- target-aware job readiness;
- scheduler traversal policy over ready work;
- restart/reuse/invalidation policy;
- provenance indexing;
- downstream blocking;
- export policy.

The current workflow-planning foundation validates and resolves stage contracts
and can resolve stage-level ProductType dependencies under explicit strict or
pipeline policies. It can also build target catalogs, target-aware product
availability indexes, and input-readiness frontiers for current stage-target
pairs. It does not expand jobs, execute operations, create attempts, register
products/artifacts, choose exact input products among multiple matches, decide
reuse/output suppression, or mutate storage.

The first backend foundation is declarative only. It defines operation contracts
and fake backend capability declarations, but it does not yet execute jobs,
create attempts, register products/artifacts, or simulate backend failures.

## 11. ORCA parsing and artifact stance

Alpha should use a small native molsemble ORCA parser for exact alpha needs:

- normal termination;
- optimization convergence marker;
- final/single-point energy;
- final optimized geometry;
- basic failure markers;
- required artifact checks.

Do not make ASE the primary ORCA parser dependency. cclib or ORCA OPI may be evaluated later as optional parser/adaptor layers.

Alpha ORCA artifact handling distinguishes GBW and Molden:

- `gbw_file` is the ORCA-native artifact to preserve and may support future ORCA-native follow-up calculations.
- `molden_file` is generated when a user requests an external wavefunction-like exchange artifact, especially for future Multiwfn workflows.
- `electronic_structure_artifact_bundle` may be used as a grouping Product, but it must list the exact artifact formats included.

Molden generation likely uses an ORCA-provided conversion utility such as `orca_2mkl`; the exact command path is an implementation detail to confirm before ORCA execution work.

## 12. Alpha scope

Alpha includes:

- YAML workflow config;
- CSV + SMILES input;
- Entry/System/Conformer records;
- RDKit conformer generation;
- ORCA geometry optimization;
- ORCA single-point calculation stage;
- GBW preservation;
- Molden generation when requested;
- filesystem artifact store;
- attempt directories;
- global registries;
- strict restart/reuse checks;
- basic export of computational products, statuses, artifact references, and provenance;
- fake/test backend.

Alpha excludes:

- SDF;
- general XYZ and OpenXYZ;
- xTB;
- CREST;
- Multiwfn;
- ORCA frequencies;
- `.orcacosmo`;
- Gaussian, Psi4, PySCF;
- native Slurm;
- database storage;
- molsemble-level pruning;
- connectivity/stereochemistry validation;
- derived/follow-up runs as a user-facing feature.

## 13. Dependency principles

The standard alpha installation should include RDKit because CSV + SMILES -> RDKit conformer generation is the primary alpha path.

This is a packaging/user-experience decision, not permission to make RDKit part of the core architecture. RDKit imports must remain lazy and localized to RDKit-specific modules or tests. Backend-neutral modules such as `molsemble.core`, `molsemble.workflow`, and `molsemble.storage` must not import RDKit or store RDKit objects.

Pandas may be used later if molsemble table I/O or export functionality justifies it. Do not require pandas merely because RDKit is present or assumed to provide it transitively. If pandas is added, it should serve user-facing table handling, not storage identity, registry logic, or core workflow semantics.

External programs such as ORCA, xTB, Multiwfn, Gaussian, and CREST are configured through executable or wrapper paths. They are not Python package dependencies.

Target Python version for alpha is Python 3.11 or newer. Ruff is the initial lint/style tool unless an ADR replaces it.

## 14. Testing principles

Normal CI must not require real external QChem programs.

Core tests should cover:

- models;
- config loading;
- capabilities/contracts;
- fake backend workflows;
- storage/manifests;
- fingerprints/invalidation;
- restart/resume;
- status/error layering;
- export;
- parser fixtures.

External tests should be optional and marked, for example `external_orca`.

A fake backend is required to prove workflow semantics, fan-out, attempts, restart, invalidation, status propagation, and architecture extensibility. The current fake backend layer declares operation capabilities only; executable fake behavior remains future workflow/execution work.

## 15. Documentation principles

README should stay concise.

Full docs should later cover:

- core concepts;
- workflow YAML;
- systems CSV;
- backend setup;
- run directory and provenance;
- restart/resume;
- troubleshooting;
- adding backends;
- testing.

Docs must distinguish implemented alpha functionality from planned post-alpha functionality.

## 16. Open questions

Remaining open questions are implementation-level, not core design blockers:

- exact CLI syntax;
- exact first public Python API;
- exact ORCA Molden generation command path;
- exact storage record schema details;
- exact minimal export columns;
- exact timing for adding pandas, if table functionality justifies it.
