# molsemble Decisions

This file records lightweight chronological decisions. Use ADRs in `docs/adr/` for major architectural decisions requiring alternatives and consequences.

Decision statuses:

- `Accepted`: current decision.
- `Incorporated`: decision has been absorbed into active docs or code and is not usually reread.
- `Superseded`: decision is no longer current and should be followed only through the superseding decision.
- `Archived`: decision is historical context and should not be read by default during normal implementation.

Important current knowledge from decisions should be reflected in active project-control files. Archived or superseded decisions are historical context.

## 2026-05-12 - Use Entry instead of ChemicalEntry

Decision:
Use `Entry` as the user-facing input/dataset grouping object.

Reason:
The term is shorter, less chemically overcommitted, and compatible with dataset rows and non-classical inputs.

Status:
Accepted.

## 2026-05-12 - Charge and multiplicity live at System level

Decision:
A `System` represents a concrete computational chemical state including charge and multiplicity.

Reason:
Charge and multiplicity jointly define the electronic calculation target.

Status:
Accepted.

## 2026-05-12 - Workflows are explicit and product-aware

Decision:
Users define explicit stages and product dependencies. molsemble does not infer complete scientific workflows from final requested descriptors.

Reason:
Geometry preparation and descriptor meaning are scientifically workflow-dependent.

Status:
Accepted.

## 2026-05-12 - Support controlled fan-out

Decision:
A workflow may allow one product, such as an optimized geometry, to feed multiple downstream stages.

Reason:
Real descriptor workflows often require several SCF/property levels from the same geometry.

Status:
Accepted.

## 2026-05-12 - Use StageKind above BackendOperation

Decision:
`StageKind` is an abstract workflow operation implemented by backend operations.

Reason:
This prevents ORCA, xTB, Gaussian, or other program commands from becoming the top-level workflow model.

Status:
Accepted.

## 2026-05-12 - Use single_point_calculation for alpha ORCA SP stages

Decision:
Use `single_point_calculation` as the alpha StageKind for ORCA SP/electronic-structure stages rather than `wavefunction_generation`.

Reason:
A single-point calculation may produce energy, GBW, Molden, and related artifacts. Calling the whole StageKind wavefunction generation is too narrow and can imply WFN/WFX export semantics that alpha does not promise.

Status:
Accepted.

## 2026-05-12 - Use filesystem storage with manifests and registries

Decision:
Alpha uses filesystem run directories, local manifests, and global JSONL registries.

Reason:
This is inspectable, HPC-friendly, and avoids database complexity in alpha.

Status:
Accepted.

## 2026-05-12 - Preserve job attempts

Decision:
Reruns create new attempts instead of overwriting previous job outputs.

Reason:
Failed QChem jobs often contain diagnostic information and are required for robust provenance.

Status:
Accepted.

## 2026-05-12 - Product/artifact model is reference-based, not a strict tree

Decision:
Products and artifacts are modeled through explicit references, scopes, manifests, and registries rather than as a strict directory-containment tree.

Reason:
Products may be job-, conformer-, ensemble-, system-, entry-, or run-scoped. One product may be backed by several artifacts, and artifact bundles may support several parsed products.

Status:
Accepted.

## 2026-05-12 - Alpha input is CSV + SMILES

Decision:
First alpha supports CSV systems tables with SMILES, charge, and multiplicity.

Reason:
This keeps alpha input narrow and is enough to prove the architecture.

Status:
Accepted.

## 2026-05-12 - RDKit is a standard alpha dependency

Decision:
RDKit is part of the standard alpha runtime dependency set.

Reason:
The primary alpha input path is CSV + SMILES -> RDKit conformer generation. A no-RDKit alpha installation would not support the main documented workflow.

Status:
Accepted.

## 2026-05-12 - Keep RDKit imports backend-isolated

Decision:
Although RDKit is a standard alpha dependency, importing `molsemble`, `molsemble.core`, `molsemble.workflow`, or `molsemble.storage` must not import RDKit. RDKit objects must not be stored in backend-neutral records or manifests.

Reason:
This preserves a clean architecture and keeps future prepared-geometry workflows possible without redesigning core records.

Status:
Accepted.

## 2026-05-12 - SDF is post-alpha

Decision:
SDF import is useful but not required for first alpha.

Reason:
CSV + SMILES is enough to prove the alpha architecture.

Status:
Accepted.

## 2026-05-12 - General XYZ waits for OpenXYZ

Decision:
General XYZ input modes are excluded from alpha pending OpenXYZ design.

Reason:
This avoids introducing ad hoc XYZ metadata conventions before the intended lightweight spec exists.

Status:
Accepted.

## 2026-05-12 - ORCA alpha uses GBW internally and Molden on request

Decision:
ORCA alpha preserves GBW as the native ORCA artifact and generates Molden when a wavefunction-like exchange artifact is requested.

Reason:
Multiwfn can consume Molden, while GBW remains useful for ORCA-native continuation/property jobs.

Status:
Accepted.

## 2026-05-12 - Native ORCA parser for alpha

Decision:
Alpha uses a small native molsemble ORCA parser for exact alpha needs rather than making ASE the primary parser dependency.

Reason:
molsemble needs ORCA job semantics, artifact checks, status mapping, and restart behavior beyond ASE's calculator-oriented parsing. cclib and ORCA OPI may be evaluated later.

Status:
Accepted.

## 2026-05-12 - Connectivity validation and pruning are post-alpha

Decision:
Alpha does not include dedicated connectivity validation or molsemble-level pruning.

Reason:
Both are important but not required to prove the core engine.

Status:
Accepted.

## 2026-05-12 - Do not require pandas merely because RDKit is required

Decision:
Pandas is not required in alpha merely because RDKit is required. Pandas may be added later if molsemble table input/export implementation benefits from it.

Reason:
Dependency decisions should be driven by molsemble functionality, not assumed transitive dependencies. Pandas must not become part of storage identity, registry logic, or core workflow semantics.

Status:
Accepted.

## 2026-05-12 - Alpha run directories are single-writer

Decision:
Alpha assumes one molsemble process writes to a run directory at a time.

Reason:
Concurrent writers require an explicit concurrency or database-backed storage design and should not be introduced implicitly.

Status:
Accepted.

## 2026-05-12 - Do not implement locking module in alpha architecture

Decision:
Do not include a dedicated `locking.py` module in the alpha target architecture.

Reason:
Alpha has a single-writer assumption. Locking suggests a concurrency design that is not yet specified. Interrupted runs should be handled through status, manifests, attempts, and artifact checks.

Status:
Accepted.

## 2026-05-12 - Alpha exports are computational-product exports, not descriptor-rich exports

Decision:
First alpha exports structured computational products, statuses, artifact references, and provenance. Descriptor-rich exports become a stronger post-alpha goal once Multiwfn or equivalent postprocessing is added.

Reason:
The first alpha excludes Multiwfn and most descriptor extraction. Overpromising descriptor-rich output would mislead development and users.

Status:
Accepted.

## 2026-05-12 - Presets are post-alpha

Decision:
Workflow presets are post-alpha unless a later explicit task changes this. Alpha workflows should be explicit YAML stage recipes.

Reason:
Presets are useful user-facing sugar, but implementing them too early can hide workflow semantics before the explicit model is stable.

Status:
Accepted.

## 2026-05-12 - Python 3.11 or newer

Decision:
Alpha targets Python 3.11 or newer.

Reason:
This provides a modern baseline and avoids early compatibility work for older Python versions.

Status:
Accepted.

## 2026-05-12 - Use Ruff as initial style tool

Decision:
Use Ruff as the initial lint/style tool instead of flake8.

Reason:
Ruff is fast, modern, and can centralize lint/style configuration in `pyproject.toml`.

Status:
Accepted.

## 2026-05-12 - LGPL-3.0-or-later license

Decision:
molsemble is intended to use LGPL-3.0-or-later.

Reason:
The project is scientific infrastructure. LGPL keeps the library itself open while remaining usable in broader workflows.

Status:
Accepted.

## 2026-05-12 - Include GPL and LGPL license texts

Decision:
Keep `COPYING` with GPL-3.0 text and `COPYING.LESSER` with LGPL-3.0 text alongside `LICENSE.md`.

Reason:
LGPL-3.0 is a supplement to GPL-3.0, so redistributions should keep both canonical texts available.

Status:
Accepted.

## 2026-05-12 - Use task branches and Conventional Commit-style squash messages

Decision:
Development should normally use one task branch per task. Reviewed task branches should normally be squash-merged as one task-level commit when practical. Final commit messages should follow Conventional Commit style.

Reason:
The project is developed with AI assistance, where branch history may contain exploratory edits. Squash commits keep integration history readable and map commits to task-level units of work. Conventional Commit-style messages make history easier to scan by subsystem and change type.

Status:
Accepted.

## 2026-05-13 - Use main as stable branch and dev as integration branch

Decision:
`main` is the last stable or approved branch. `dev` is the main development integration branch. Task branches normally start from `dev` and are merged back into `dev`. Promotion from `dev` to `main` is performed manually through a GitHub pull request and release gate.

Reason:
This separates stable project history from active AI-assisted implementation work while preserving task-level commits on the development branch. It also keeps future public releases and approved alpha states easy to identify.

Status:
Accepted.

## 2026-05-13 - Require explicit user command for Git history and publication operations

Decision:
AI assistants may inspect Git state and prepare requested file changes, but they must not merge, squash, rebase, reset, rewrite history, force-push, tag, release, push branches, work directly on `main`, or open/close/merge pull requests unless the user gives an explicit direct command for that operation.

Reason:
AI-assisted work may involve exploratory edits. Git history, branch promotion, tags, releases, and pull requests are repository-control operations that should remain under direct user authorization.

Status:
Accepted.

## 2026-05-13 - Separate active project context from historical development context

Decision:
Active project context consists of `AGENTS.md`, core project docs, `project/STATUS.md`, `project/BACKLOG.md`, and the active task file. Completed tasks, completed sessions, archived decisions, superseded ADRs, and old milestone notes are historical context and should not be read by default during normal implementation. Important current knowledge must be promoted into active project-control files before historical files are archived.

Reason:
Keeping all historical AI-development material in default context would waste model context and may reintroduce outdated instructions. Keeping the material as historical context preserves auditability and process-analysis value without polluting normal implementation.

Status:
Accepted.

## 2026-05-13 - Record reusable task-formulation lessons

Decision:
Completed tasks and substantial sessions should record reusable lessons about
task formulation, validation commands, testing style, review criteria, and
AI-assisted development workflow. General lessons should be promoted into
planning templates or README files, while detailed raw history remains in the
task/session notes.

Reason:
The project should learn from AI-assisted development without making historical
session logs part of the default context. Promoting general lessons keeps future
task prompts better specified while preserving active-context hygiene.

Status:
Accepted.

## 2026-05-13 - Allow explicit direct-to-dev mode during private solo development

Decision:
During private solo pre-alpha development, the user may explicitly choose a
chat-led direct-to-`dev` workflow for small or architecture-forming tasks. In
that mode, task discipline still applies: use task files, run validation, update
session/status notes, and integrate changes as one atomic user-made commit on
`dev` or an amend to the current task commit. Task branches remain the safer
default for larger, parallel, or public-facing work.

Reason:
While core architecture is still being solidified, a chat-led direct-to-`dev`
workflow reduces friction and avoids unnecessary branch/prompt/patch duality.
The key invariant is task-level atomicity and explicit user control, not always
the physical presence of a task branch.

Status:
Accepted.

## 2026-05-13 - Use Pydantic v2 for core records

Decision:
Use Pydantic v2 for backend-neutral core record validation, frozen record models,
JSON serialization, and future manifest/registry-style records.

Reason:
molsemble needs strict, explicit, serializable records for entries, systems,
conformers, workflows, stages, jobs, attempts, products, artifacts, validations,
and future storage manifests. Implementing this manually with dataclasses would
create custom validation and serialization code too early. Pydantic v2 provides a
focused validation layer while keeping workflow orchestration, storage policy,
and backend behavior outside Pydantic.

Boundaries:
Pydantic must not become an ORM, storage engine, workflow engine, or hidden
source of orchestration semantics. Core records must remain backend-neutral and
must not import RDKit or backend modules.

Status:
Accepted.

## 2026-05-13 - Use PyYAML and standard-library CSV for config loading

Decision:
Use PyYAML for user-authored workflow YAML loading and Python's standard-library
`csv` module for alpha systems CSV/TSV loading. Do not add pandas for the
current config-loading layer.

Reason:
Workflow YAML requires a YAML parser, and PyYAML is sufficient for the initial
human-authored config format. The alpha systems table loader needs only strict
header/row validation, scalar parsing, duplicate-ID detection, and conversion to
core records; standard-library `csv` is enough for this. Pandas can be added
later if user-facing table import/export functionality justifies it.

Status:
Accepted.

## 2026-05-13 - Treat config IDs as local provenance anchors

Decision:
`workflow_id` and `stage_id` in config records are local provenance anchors, not
global run identities. Users may omit `workflow_id`, which defaults to
`workflow_001`, and may omit `stage_id`, which is generated deterministically
from stage order. `entry_id` and `system_id` remain explicit required systems-table columns in alpha.

Reason:
Workflow and stage IDs are useful local references for config-derived records,
but executed runs will need separate run identity and workflow fingerprints.
Automatic entry/system ID generation is deferred because row-number IDs are
unstable under table edits, while chemistry-derived IDs require chemical
normalization decisions outside generic config loading.

Status:
Accepted.

## 2026-05-13 - Keep generic config loading structural and chemistry-blind

Decision:
The generic config layer validates input structure, required fields, simple data
types, duplicate IDs, JSON-compatible settings/metadata, and known product
vocabulary. It does not parse SMILES chemically, validate backend capabilities,
construct execution plans, or decide whether a workflow can run.

Reason:
Config loading should remain independent of RDKit and backend implementation
details. Chemical parseability belongs to the RDKit backend or an explicit RDKit
preflight operation. Backend capability validation and workflow executability
belong to the workflow/backend layers.

Status:
Accepted.

## 2026-05-14 - Use RunStore as filesystem run-storage facade

Decision:
Use `RunStore` as the initial filesystem-backed storage facade for one concrete
molsemble run directory. `RunStore` creates and opens run directories and manages
storage files, but it is not a workflow runner, planner, executor, or backend
interface. `run_id` is required explicitly when creating a run store and
identifies one concrete execution/storage instance; it is separate from local
`workflow_id`.

Reason:
A run directory needs a small storage API before workflow execution exists.
Keeping `RunStore` storage-only prevents storage code from absorbing workflow
planning or backend execution responsibilities. Requiring explicit `run_id`
avoids premature run-naming policy in the low-level storage layer.

Status:
Accepted.

## 2026-05-14 - Use top-level manifests and global JSONL registries as storage foundation

Decision:
The first storage foundation writes top-level `run.json`, `workflow.json`, and
`status.json` manifests plus global JSONL registries under `registry/` for
entries, systems, conformers, stages, jobs, attempts, products, artifacts, and
validations. The workflow manifest stores a workflow fingerprint based on the
stored workflow and stage records.

Reason:
Top-level manifests provide a simple source of truth for run identity, workflow
snapshot, storage schema version, and status. Global JSONL registries provide a
stable, backend-neutral indexing layer before nested entity/job/attempt layout
and artifact-registration semantics are implemented.

Status:
Accepted.

## 2026-05-14 - Use same-directory atomic replacement for storage writes

Decision:
Storage helpers should write important text, JSON, and JSONL files through a
temporary file in the target directory followed by filesystem replacement.

Reason:
Run manifests and registries should not normally be left half-written if the
process is interrupted during a write. Same-directory replacement is a simple
filesystem-level safety primitive consistent with the alpha single-writer
assumption.

Status:
Accepted.

## 2026-05-14 - Use a narrow explicit StageKind vocabulary for the first backend contracts

Decision:
The initial implemented StageKind vocabulary contains only `conformer_generation`,
`geometry_optimization`, and `single_point_calculation`.

Reason:
These are the stage kinds required for the first alpha path and the fake backend
contract foundation. Keeping the vocabulary small prevents premature planning
semantics from leaking into the workflow engine. New StageKinds require design
review because they may affect product dependencies, stage expansion, and reuse
semantics.

Status:
Accepted.

## 2026-05-14 - Keep backend operation contracts declarative before execution

Decision:
Use `BackendOperation` and `BackendOperationRegistry` as declarative capability
contracts before implementing workflow planning or backend execution. A backend
operation declares its backend name, operation name, StageKind, consumed and
produced product types, setting-name categories, expected artifacts, and
metadata. The registry validates lookup and StageRecord compatibility, but it is
not an executor or planner.

Reason:
The workflow layer needs a stable way to ask whether a stage refers to a known
backend operation before job expansion and attempt execution exist. Keeping the
contract declarative prevents backend declarations from absorbing workflow
policy, storage mutation, or execution behavior too early.

Status:
Accepted.

## 2026-05-14 - Start fake backend as capability declarations only

Decision:
The first fake backend layer declares `fake.generate_conformers`, `fake.optimize`,
and `fake.single_point` operation contracts, but does not execute jobs, create
products/artifacts, simulate failures, or test restart behavior.

Reason:
Executable fake behavior needs planner, job, attempt, product-registration, and
storage-context semantics that are not implemented yet. Declaring fake
capabilities now lets backend-contract tests exist without prematurely designing
runtime execution paths.

Status:
Accepted.

## 2026-05-15 - Use ResolvedStage as a behavior-light planning container

Decision:
The workflow planner stores backend-resolved stages as immutable `ResolvedStage`
records containing the original `StageRecord`, the matched `BackendOperation`,
and effective consumed/produced ProductTypes. Planner logic remains in functions
such as `build_workflow_plan(...)` rather than on `ResolvedStage` methods.

Reason:
The planner needs a readable resolved-stage representation without turning stage
records into smart workflow objects too early. Storing the matched operation in
an in-memory plan avoids repeated registry lookups and makes the plan a stable
snapshot of resolved capabilities. If plan serialization is added later, it can
serialize operation keys and effective contracts rather than Python object
identity.

Status:
Accepted.

## 2026-05-15 - Treat StageRecord.index as canonical order, not a dependency graph

Decision:
`StageRecord.index` defines deterministic top-level workflow order. The planner
canonicalizes stages by index and rejects duplicate or non-contiguous indexes,
but index order alone is not treated as a complete DAG or exact dependency
selector.

Reason:
A stable stage order is useful for validation, provenance, and later expansion.
However, branching and fan-out workflows can have several earlier producers for a
ProductType, so producer selection requires explicit dependency-resolution
policy or explicit selector semantics rather than being inferred from index order
alone.

Status:
Accepted; refined by the TASK-007 dependency-resolution policy decisions.

## 2026-05-15 - Use coarse product availability before stage dependency resolution

Decision:
The first workflow planner validates only coarse upstream ProductType
availability: every consumed ProductType must be produced by at least one earlier
resolved stage. The planner itself does not choose the exact upstream product
instance or producer stage.

Reason:
This catches obviously invalid workflows without introducing premature job,
product-instance, selector, or fan-out semantics into the planner. Stage-level
dependency resolution belongs in a separate workflow layer; product-instance
wiring remains future work.

Status:
Accepted; refined by the TASK-007 dependency-resolution policy decisions.

## 2026-05-15 - Keep dependency resolution separate from workflow contract planning

Decision:
Stage-level dependency resolution is implemented as a separate workflow layer in
`molsemble.workflow.dependencies`, using `WorkflowPlan` as input. The workflow
planner remains responsible for stage identity, backend-operation compatibility,
effective product contracts, and coarse upstream ProductType availability.

Reason:
Separating dependency resolution prevents `build_workflow_plan(...)` and
`ResolvedStage` from becoming a premature execution/DAG engine. It keeps the
planner focused on contract resolution while allowing later explicit selectors,
job expansion, and product-instance wiring to build on a distinct dependency
plan.

Status:
Accepted.

## 2026-05-15 - Use explicit dependency-resolution policies

Decision:
Stage-level product dependency inference uses an explicit
`DependencyResolutionMode`. `STRICT` mode infers a dependency only when exactly
one earlier stage produces the consumed ProductType. `PIPELINE` mode treats the
canonical stage list as a linear refinement pipeline and selects the latest
earlier producer.

Reason:
Stage order and dependency edges are related but not identical. A silent
latest-producer rule is convenient for simple linear workflows, but it can hide
mistakes in branching workflows. Making the policy explicit keeps strict DAG-like
validation available while still supporting ergonomic pipeline-style alpha
workflows.

Status:
Accepted.

## 2026-05-15 - Preserve candidate producers in stage dependencies

Decision:
`StageDependency` records store the selected producer stage and all candidate
producer stages that were available for the consumed ProductType.

Reason:
Pipeline/latest-producer resolution is a policy choice. Recording candidates
keeps that choice inspectable and preserves useful diagnostics for future
planning, logging, and user-facing validation reports.

Status:
Accepted.

## 2026-05-15 - Treat product contracts as semantic sets with canonical order

Decision:
Explicit stage `consumes` and `produces` contracts are compared to backend
operation contracts as semantic sets, not tuple-order-sensitive sequences.
Duplicate explicit product entries are invalid. Effective product contracts in
`ResolvedStage` are normalized to the registered backend operation's declared
order.

Reason:
Product contract order in user configuration should not carry semantic meaning,
but downstream planning benefits from deterministic order. Backend-operation
order provides the canonical order while still accepting user configs that list
the same product types in a different order.

Status:
Accepted.

## 2026-05-15 - Backend operations declare target scope before job expansion

Decision:
`BackendOperation` has a required `target_scope` field using `ProductScope`. The
field declares the scope of the record/object targeted by one future logical job
of that backend operation. The initial fake declarations are system-targeted for
`fake.generate_conformers` and conformer-targeted for `fake.optimize` and
`fake.single_point`.

Reason:
Future job expansion must fill `JobRecord.target_type` and `target_id`, but it
should not guess whether an operation runs once per system, conformer, or another
scope. Storing target scope on the backend-operation contract keeps this
semantics declarative and available to planning layers without adding execution,
storage mutation, or backend runtime behavior. Target scope belongs to operation
contracts rather than StageKind globally, because future backends may implement a
stage kind at a different granularity.

Status:
Accepted.

## 2026-05-15 - Use product output specs as the canonical operation output contract

Decision:
`BackendOperation.outputs` is the canonical declaration of products produced by
an operation. Each output is a `ProductOutputSpec` with ProductType, output
ProductScope, and `OutputMultiplicity`. `BackendOperation.produces` is a derived
ProductType tuple retained for StageRecord compatibility and stage-level
planning.

Reason:
Future product registration must know not only which ProductTypes an operation
can create, but also the scope and expected multiplicity of those outputs. A
system-targeted conformer-generation job can produce one-or-more conformer-level
geometry products, while conformer-targeted optimization and single-point jobs
produce one conformer-level scientific product and job-level raw output bundles.
Keeping outputs as the canonical contract avoids drift between separate
`produces` and output-scope declarations while preserving the simpler ProductType
view needed by existing planning code.

Status:
Accepted.

## 2026-05-15 - Separate workflow dependencies, readiness, and traversal

Decision:
Workflow dependency semantics, target/job readiness, and scheduler traversal are
separate architectural concepts. Stage order and stage-level dependencies define
what may depend on what. Readiness determines whether a specific stage-target
pair can run with currently available inputs. Traversal policy chooses among
ready jobs.

Reason:
A stage list and dependency plan should not force one executor traversal order.
The same workflow semantics should support stage-barrier execution for simple
alpha validation and later system-major execution for more user-friendly partial
progress without changing backend contracts, storage identity, or product
records.

Status:
Accepted.

## 2026-05-15 - Implement stage-barrier first but preserve system-major compatibility

Decision:
The first alpha executor may implement only `stage_barrier` traversal. A
`system_major` traversal policy is planned as an end-alpha stretch task or an
early post-alpha execution-polish task. Entry-major traversal remains deferred
until entry-level execution semantics justify it.

Reason:
Stage-barrier traversal is simpler to implement, validate, and debug for the
first fake/RDKit/ORCA execution path. System-major traversal is still important
for molecular workflows and remote job organization, so target catalogs,
readiness, job identity, storage layout, and restart/reuse logic must not bake in
stage-barrier assumptions.

Status:
Accepted.

## 2026-05-15 - Keep conformer enumeration local but registry identity global

Decision:
Conformer enumeration is conceptually local to each System. Human-readable path
segments and remote job-name slugs may use local labels such as `conf_0004`
combined with entry/system context. Registry identities, job target IDs, and
product provenance must remain globally unambiguous within a run. Paths and
slugs are not identity.

Reason:
Local conformer numbering is natural for chemistry and for remote job names, but
global JSONL registries and `JobRecord.target_id` need unambiguous identifiers.
Using globally unique registry IDs while allowing local path labels preserves
both usability and safe provenance.

Status:
Accepted.


## 2026-05-15 - Use TargetCatalog as traversal-neutral target view

Decision:
The workflow layer uses `ExecutionTarget` and `TargetCatalog` as an in-memory,
traversal-neutral view of currently known entry, system, and conformer targets.
The catalog supports queries by scope, entry, and system. It rejects unsupported
target scopes such as job, attempt, and run. It does not schedule jobs, resolve
product-instance availability, read/write storage, or execute backends.

Reason:
Future job readiness and traversal policies need a normalized list of executable
targets with parent context. Keeping this as a catalog rather than a scheduler
preserves compatibility with both initial `stage_barrier` traversal and later
`system_major` traversal.

Status:
Accepted.

## 2026-05-15 - Use ProductAvailabilityIndex for target-aware product lookup

Decision:
The workflow layer uses `ProductAvailabilityIndex` as an in-memory query view
over known `ProductRecord` instances and a `TargetCatalog`. The index answers
exact availability questions for entry-, system-, and conformer-scoped targets,
with optional filters by ProductType and producer stage ID. Only
`ProductStatus.AVAILABLE` products count as available. Unsupported scopes such as
job-scoped raw output bundles do not participate in target-aware availability
lookup.

Reason:
Job readiness needs a stable way to ask whether required inputs are already
available for a specific target, but this should not be mixed with job expansion,
exact dependency selection, storage reads/writes, product registration, or
executor traversal. Keeping availability as a pure query layer preserves the
separation between dependency semantics, readiness, and traversal.

Status:
Accepted.


## 2026-05-15 - Use WorkflowReadinessFrontier for input-readiness only

Decision:
The workflow layer uses `WorkflowReadinessFrontier` as an in-memory
input-readiness snapshot over a `WorkflowDependencyPlan` and a
`ProductAvailabilityIndex`. The frontier contains `StageTargetReadiness` records
for current stage-target pairs and `InputProductRequirement` records for consumed
ProductTypes. Readiness uses exact target-aware product availability and the
producer stage selected by dependency resolution.

Reason:
Job expansion needs to know which stage-target pairs have their required inputs
available, but that question is distinct from job creation, job identity, input
product selection, storage-backed registration, output/reuse suppression, backend
execution, and scheduler traversal. Keeping readiness as a pure query layer
preserves the accepted separation between dependency semantics, readiness, and
traversal.

Status:
Accepted.
