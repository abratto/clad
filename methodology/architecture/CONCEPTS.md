# Concepts

A **concept** is the unit of legibility in a WYSIWID system. It is a
small, independent state machine that models one user-facing capability.
Concepts are *polymorphic*: they do not know whose data they are managing
or what the surrounding system looks like. They are *self-contained*:
their state is theirs alone, and they expose behaviour only through
named actions.

## Anatomy

Every concept spec has four sections.

### 1. Concept header

```
concept PasswordAuth [UserId]
purpose
    to verify a principal by userId + password
```

The `concept` keyword announces a spec in the WYSIWID language. The
name is a **noun phrase in PascalCase that names the capability, not the
entity the capability acts over**. Prefer a purpose-oriented name — a
gerund or noun phrase such as `Posting`, `Authentication`, `Upvoting`,
`Profiling` — over an entity noun such as `Post`, `User`, `Comment`.

The entity is a *different* type. A concept owns a **set of
individuals** (entities with identity), and those individuals have their
own type name, which appears in the `## State` section — never in the
concept name. `PasswordAuthentication` (the capability) owns a set of
`User` individuals. Naming the concept `User` conflates the two: it
names the thing in the set, not the behaviour that chunks around a
purpose — the trap Daniel Jackson describes in *Why concepts aren't
objects* (he regrets his own `Post` rather than `Posting`).

`UserService` is wrong for a different reason: the `Service` suffix is
incidental machinery, not a purpose. `PasswordAuthentication` and
`Posting` are good names; `User` and `UserService` are both
entity-shaped.

Type parameters in brackets make the concept polymorphic: `PasswordAuth
[UserId]` says `PasswordAuth` can manage credentials for any kind of
user identifier without depending on the `User` concept.

### 2. State — relational notation

The data the concept owns, expressed as typed relations with multiplicity
annotations. This notation is adapted from the WYSIWID paper (Meng &
Jackson, Onward! 2025), which uses the form `field: SubjectType -> FieldType`.
Multiplicity annotations are a CLAD extension required by Stage 03b's
CSDP data modeling.

```
passwordHash: UserId -> PasswordHash        -- mandatory
failedAttempts: UserId -> Int               -- mandatory, default 0
lockedUntil: UserId -> Timestamp            -- optional
```

Multiplicity annotations:
- `mandatory` — every instance of the subject must have this field
- `optional` — may be absent
- `conditional mandatory: <condition>` — mandatory only when the condition holds
- `zero or more` — multi-valued relation

For stateless concepts:
```
*None.* <ConceptName> is stateless. All data is read on-demand from
flow tokens and upstream action payloads.
```

State is **private** to the concept. No other concept may read it directly
(hard rule R1). The only legal cross-concept read is a concept-state read in the `where`
clause in a sync spec.

**Three distinct type names, three distinct roles.** A concept spec names
three things, and they must not blur together:

1. **The concept** — a capability, named for its purpose
   (`PasswordAuthentication`), not for the entity (`User`).
2. **The individual** — the entity the concept's set ranges over (`User`).
3. **The identifier** — the identity of an individual (`UserId`).

The subject type is the individual's **identifier type**, not the concept
itself. Every state field ranges over a *set* of individuals:
`username: UserId -> String` says "for each user, a username." The thing to
the left of the arrow is the identity type (`UserId`), never the concept's own
name. When the concept is named after the entity (`concept User`), the entity
can no longer appear as the subject without modelling one object rather than a
set — rename the concept to its purpose (`UserNaming`) and `User` becomes a
free, correctly-scoped individual type.

A state block that lists *untyped* field names — `userid, username,
password, email` — is the object-oriented trap: it models one object's
instance variables, and then an action like `authenticate(username, password)`
cannot answer "which user?". The concept owns the *set*; the subject is the
*individual*. Typed fields in any form are fine — a relation
(`username: UserId -> String`), a collection (`leadLog: List<LeadRecord>`), a
map (`attorneyStatus: Map<AttorneyId, Availability>`) — what is never fine is a
bare name with no type at all. (`verify_concept_state_relational.py` enforces
this at Stage 02.)

**Optional `entity <Name>`.** When the individual has a natural entity name
distinct from its identifier type, declare it in the concept header:

```
concept AccountEnrollment [AccountId]
entity Account
```

The `## State` subject remains the identifier type (`AccountId`) per the rule
above; Stage 03b uses `entity Account` to name the conceptual object type
(`object-type Account identified-by AccountId`) and its facts over `Account`.
This keeps the concept set-oriented and the data model faithful to ORM's
entity/reference-scheme distinction. Without `entity`, an identifier-named
entity (`AccountId`) is used, which is legal but less legible.

**Separate views, even when they share a noun.** A `User` concept should not
hold `username, password, email, displayname` together — those belong to
different capabilities (naming, authentication, profiling) and different
owners. Tease them apart: `username` to a naming concept, `password` to
`PasswordAuth`, `email`/`displayname` to a profile concept. If two fields serve
different purposes, they are two concepts' state, not one concept's.

### 3. Actions — case-split notation

The verbs the concept exposes. Each action lists every possible output as
a separate indented case-split block. This makes exhaustiveness visible
at a glance and maps directly to the action's outcome case-split invoked in
Stage 04.

Two formats are available:

**Format A — precondition/postcondition** (for actions whose failures are
pure state-guard violations). A failed precondition causes **refusal**
(`:outcome "refused"`) — the action does not execute, no state changes,
and syncs match on `[ refused ]`. Use this when the action either succeeds
fully or is meaningless to attempt.

**Format B — case-split error outcomes** (for actions whose failures are
state-mutating). Each failure is a named outcome (`[ ok ]`, `[ error:
"badPassword" ]`). Use this when a failure pathway still mutates state
(e.g. incrementing a counter).

Format A example (precondition refusal):

```
lookupByUsername [ username: String ] => [ userId: UserId ]
    precondition {
        username in Dom(State.username)
    }
    postcondition {
        State.username[userId] == username
    }
    no state change
    flow token: { action: "User.lookupByUsername", username, userId, outcome: "FOUND" }
```

Format B example (case-split error outcomes):

```
verify [ userId: UserId ; password: String ] => [ ok ]
    password matches credentials[userId] and account is not locked
    clears failedAttempts[userId]
    flow token: { action: "PasswordAuth.verify", userId, outcome: "ok" }

verify [ userId: UserId ; password: String ] => [ error: "invalidPassword" ]
    userId is registered but password did not match
    increments failedAttempts[userId]; if counter reaches threshold,
    sets lockedUntil[userId] to now + 15 minutes

verify [ userId: UserId ; password: String ] => [ error: "locked" ]
    lockedUntil[userId] is in the future
    no state change

verify [ userId: UserId ; password: String ] => [ error: "unknownPrincipal" ]
    userId has no registered credential
    no state change
```

Rules:
- One block per outcome — do not collapse two outcomes into one block (R9).
- **Precondition failures are refusals, not error outcomes.** If a failure
  does not mutate state, use Format A with a `precondition` block. If a
  failure does mutate state (e.g. incrementing a counter), use Format B
  with a named `error:` outcome.
- The flow token is declared in the happy-path block only.
- The password is **never** in the flow token.
- Actions are the *only* way the outside world influences the concept.

### 4. Operational principle — sync notation trace

A witness trace of the typical happy path, written in `after`/`then`
sync notation. This is the WYSIWID heart of the spec: if a reader can
follow the operational principle, they understand the concept.

The notation mirrors Stage 03 sync files, making it directly traceable:
`after` = `when`, `then` = `then`. Happy path, one sequence, no branching —
with one exception: a refusal that demonstrates the concept's invariant
belongs here.

**Each step after the first must depend on an earlier step's effect.** The
`after`/`then` notation reads as a sequence (`when`/`then`), so a step that is
merely another independent call — enrolling a *second, unrelated* member;
recording a *second, unrelated* title — is a fake sequence: it narrates two
invocations and witnesses nothing. When a concept has a single action and no
composition to show, witness the invariant the action's guard enforces
instead: repeat the call with the same key and show the refusal
(`=> [ error: "duplicateKey" ]`). A set-shaped action with no guard (repeated
acquisition) may show accumulation, provided the note says that is what it
shows.

```
Operational principle
---------------------
after  PasswordAuth/setPassword: [ userId: u ; password: p ] => [ ok ]
then   PasswordAuth/verify:      [ userId: u ; password: p ] => [ ok ]
-- five consecutive failures lock the account --
then   PasswordAuth/verify:      [ userId: u ; password: wrong ] => [ error: "invalidPassword" ]
-- (× 5) --
then   PasswordAuth/verify:      [ userId: u ; password: p ]     => [ error: "locked" ]
```

## What a concept must not do

- **Reference another concept.** Not by import, not by name, not by
  shared schema. If `PasswordAuth` needs to know which `User` is
  attempting, the `User` is passed in as an opaque `userId`; the
  identity of the value is the calling sync's problem.
- **Own an HTTP endpoint.** Only `Web` (or the equivalent bootstrap
  concept) exposes HTTP. A concept's actions are local function calls.
- **Cross persistence boundaries.** When persistence applies, each
  concept owns one storage region (e.g. one named graph, one schema,
  one set of tables). Reading another concept's region is a violation.

## What a concept may do

- Maintain whatever internal data structures its job requires.
- Emit flow tokens on every action.
- Define helper functions, types, and tests *internally*.

## Concurrency and lock keys

A concept is a state machine: the engine serializes its actions so each
transition is atomic. By default the lock is **concept-wide** — safe, but it
serializes every action on the concept, even for different individuals. A
concept implementation may declare a finer lock key when an action's
read-modify-write is confined to one individual.

- `stateful()` — return `false` for a stateless concept (the bootstrap
  `Web`/adapter concepts). Stateless concepts take no lock and do not touch a
  region.
- `lockKey(action, input)` — return the subject the action mutates (e.g. a
  `userId` or `postId`). Different subjects may then run concurrently; the same
  subject remains serialized.
- `lockKeys(action, input)` — return every subject for a multi-subject action.
  The engine acquires the keys in a deterministic order, so overlapping
  actions cannot deadlock.
- Leaving the defaults (no override) keeps the safe concept-wide lock.

**Declare a key only when the action's invariant is confined to that subject.**
An action that reads/writes several subjects, or enforces a cross-subject
invariant, must stay concept-wide (or declare every subject it touches). A
wrong key is a correctness defect: it lets two actions that share state run
concurrently.

**What the engine guarantees and what it does not:**

- Same-subject actions serialize; different subjects may run concurrently; the
  action remains the atomic unit.
- On the durable Rmap profile, an action's buffered writes flush in one
  transaction; the action buffer is thread-local.
- The locks are in-process. Multiple JVMs need partitioning, DB row locks, or
  optimistic concurrency.
- Sync `where` reads are not serialized with actions: the guarantee is
  per-action atomicity, not flow-snapshot isolation.
- The generic `PostgresFactStore` is best-effort (no per-action atomic flush);
  the guarantee is validated on the in-memory and Rmap stores.

See [`ENGINE.md`](ENGINE.md) §"Concurrency model" and the `Concept` Javadoc.

## Concepts are reusable, system-scope assets

A concept is the unit of reuse, not a per-feature artefact. The canonical spec
lives once in `features/_system/concepts/<Name>.concept.md`, **with its
conceptual data model and its compilation contract beside it**
(`<Name>.data-model.md`, `<Name>.contract.md`) — a feature derives a model only
when it introduces or changes the concept's state, and a contract only when it
introduces or extends the concept. a use case
**composes** it (reuse / extend / remodel / propose) rather than re-deriving
it (hard rule **R22**). Reuse is roughly 90% of design — an app is a
composition of concepts, and only the tricky ones need detailed specification
(Jackson, *The Essence of Software*).

### Proposal snapshots vs the canonical entry

A feature that introduces or extends a concept keeps a copy under its own
`stages/` — the proposal it was approved with. That copy is a **proposal
snapshot**, bound to its own Gate 2; it is *not* the current truth, and it is
supposed to go stale. The canonical entry is the only current answer, because a
concept is written whole on every promotion.

So the two artefacts say which they are:

- canonical — `<!-- canonical — derived from concept <Name>: introduced-by
  <UC-A>, current source <UC-C> -->` on the model and contract, with
  `introduced-by` / `extended-by <UC-B>, <UC-C>` in the spec header;
- snapshot — `<!-- proposal snapshot — …; canonical <kind>:
  features/_system/concepts/<Name>… -->` on the model and contract (the
  generators stamp it), and on the concept spec itself (stamped by
  `templates/concept.md`, so a hand-authored proposal carries it too). Promotion
  drops it from the canonical spec, which is identified by its location and its
  `introduced-by` / `extended-by` header rather than by a snapshot marker.

Two consequences follow, and both are mechanised:

- **Order.** Promotion replaces the whole entry, so only the concept's current
  source may promote it; re-promoting an earlier use case would roll the corpus
  back. The `extended-by` list *is* the order.
- **A feature that owns an action but is no longer the concept's current
  source** — an earlier use case whose action a later use case's extend left
  behind — **cannot promote it**: `promote-concepts` refuses by design, because
  a frozen proposal has no memory of what came after it. Route that corpus edit
  through the **R20 maintenance route** (`maintenance/<change-name>.md`), which
  edits the canonical entry deliberately and reviewably, or have the concept's
  current source re-derive and promote the change. Do not force the promotion.
  - **The tooled maintenance route.** An *additive* extension driven by the
    flow-owning feature (a new outcome/field on a shared concept) is published
    with `./clad promote-concepts --maintenance <change-name>`. The maintenance
    record lists the proposal to publish under `## Concept proposals`; its
    approved **design gate** — not the feature's Gate 2 — authorises the
    `extended-by` append, and the same additivity rules still apply (a
    drop/restate is refused). The record's `Dependent re-entry` names the
    feature's `_changes/` record, and the evidence gate requires it `closed`, so
    the corpus edit and the flow it enables land together. Use a plain
    `--feature` promotion only when the proposing feature *is* the concept's
    current source.
- **Additivity.** An extend may add fact types, constraints, actions and
  outcomes, but not drop or restate them. A deliberate removal is listed, with
  a reason, in the feature's `_config/additivity-exceptions.md` — or, when the
  removal IS the change, expressed as a `remodel` proposal with migration
  notes and historical consent (R22, maintenance change
  `concept-remodel-class`).

`quality-gate/verify_concept_additivity.py` enforces the second at Gate 2 and
Gate 3; `quality-gate/verify_concept_corpus_current.py` enforces the first
against the `_promotions/` receipts; and `verify_concept_proposals.py` requires
the snapshot header on a feature's concept proposals while its Gate 2 is still
open (approved features are grandfathered).

#### State baselines — why three comparisons exist

"Is this the concept's current state?" is answered against three different
baselines, each correct for its own question. They are not interchangeable:

- **Additivity** (`verify_concept_additivity.py`) compares the proposal to its
  **own last committed version** (read at `--base`, default `origin/main`) when
  one exists, else to the **current canonical** `## State`: does this extend
  drop a line the feature previously carried? On first authoring the canonical
  is the baseline. Comparing a *re-entering* feature to the moving canonical
  instead would flag every line a *later* feature added after it as a "drop"
  (finding 32); the proposal's own prior snapshot is the correct baseline.
- **The data-model manifest** (`artifact_parsers.feature_model_concepts`) compares
  the proposal to the **predecessor feature's frozen proposal** — did *this*
  feature change the state? Comparing to the moving canonical would make an
  earlier, completed feature look changed when a later one moves the corpus.
- **Promotion** (`promote_concepts.py`) compares the proposal to the **current
  canonical** again: would promoting it roll the corpus back?

The additivity and manifest checks read the feature's own prior artefacts because
both are about what *this* feature changed; promotion reads the canonical
because it guards against rolling the corpus back. Additivity falls back to the
canonical only on first authoring (no committed prior).

#### The `Origin` suffix names the introducer, not the source

`Origin: extends:UC-XX` / `reused:UC-XX` names the concept's **introducer** (its
`introduced-by`). It is not the concept's current source: the promotion order —
which feature may write the canonical entry — is the canonical `extended-by`
list, and `check_plan_concept_order.py` reads the suffix only for scheduling.

### Concept criteria

A good concept is:

- **user-facing** — it serves an actor's goal, not an internal refactor;
- **semantic** — its state and actions are meaningful, not mechanical;
- **independent** — it can be specified without another concept's internals
  (this is what makes it reusable);
- **behavioral** — its behavior is described by an operational principle, not
  a data schema alone;
- **purposive** — one purpose, nameable in a short verb phrase;
- **end-to-end** — the operational principle must exercise the concept alone.
  If it degenerates to "when this action happens, the state updates so",
  something is missing;
- **familiar** — novelty is rare and justified;
- **reusable** — it fits apps beyond the one that introduced it.

The mechanical subset is enforced by `quality-gate/verify_concept_criteria.py`;
the judgment subset is a human checklist in the Stage 02 contract.

### State principles

State should be sufficient (every field is needed), necessary (nothing needed
is missing), typed with **no external types** (use type parameters), and at the
most abstract structure that serves the purpose (a *set*, not a sequence,
unless ordering is used). See §"State over a set, not fields of an object" and
§"2. State — relational notation" above.

### Factoring

One apparent concept often factors into simpler concepts recomposed by syncs
(e.g. `UserSession` → `User` + `Session[User]`). A sync may expose a single
action. Concepts have **user actions** (invoked by an actor) and **system
actions** (invoked only by a sync); both belong in the spec.

### Dependence: intrinsic vs extrinsic

Concepts have **no intrinsic dependence** — this is R1, and it is what makes
them independently reusable and testable. They *do* have **extrinsic
dependence in a given app**: "in this app, `Comment` requires `Post` because
nothing else is a suitable target." That is recorded in the reviewed app-level
graph `features/_system/concept-dependence.md` (a Parnas *uses* relation), not
in any concept spec, and not derived from the sync graph. Coordination between
concepts is always syncs.

## Notation provenance

The state notation (`field: SubjectType -> FieldType`) is drawn from
the WYSIWID paper (Meng & Jackson, Onward! 2025), where Section 4
defines it with the form `field: Type -> Type`. CLAD adapts this to
`field: SubjectType -> FieldType` and adds multiplicity annotations
(as `-- mandatory | optional | ...`) for use in Stage 03b data modeling.

The case-split action notation (`actionName [ params ] => [ outputs ]`)
and the `after`/`then` operational principle trace are also from the
paper (Section 4). The underlying relational model owes a debt to
Alloy (Jackson, *Software Abstractions*, MIT Press 2006/2012). Neither
the Alloy toolchain nor the Alloy Analyzer is required — both notations
are used for precision and human readability only.

See `../reference/CITATIONS.md` for full attributions.

## Relationship to the Meng & Jackson paper

CLAD's concept specification language is aligned with the paper's
Section 4 with two intentional divergences:

| Area | Paper | CLAD |
|---|---|---|
| Multiplicity annotations | Not present | Added as `-- mandatory / optional / ...` comments for Stage 03b data modeling |
| Operational principle | Unqualified action names: `after set [...]` | Fully qualified: `after PasswordAuth/setPassword: [...]` — maintains traceability to the concept boundary |

## Is it a concept? — heuristics for agents

When deciding what belongs as its own concept (Stage 01a responsibility
map), use these tests. If you answer "no" to any of them, the thing
probably shouldn't be its own concept.

### 1. One distinct user-facing purpose

A concept does exactly one thing a user cares about. `Password` handles
authentication. `Upvote` handles expressing interest. `Trash` handles
soft-deletion. If you're tempted to add a second, unrelated action,
split it:

| ✅ Good concept | ❌ Too much |
|---|---|
| `Password` — authenticate, reset | `Account` — authenticate, set profile, manage billing, send invites |
| `Article` — CRUD, slug management | `ArticleManager` — CRUD, SEO, analytics, versioning, social sharing |

**Heuristic:** If you describe the concept in conversation and need the
word "and," you might need two concepts. "It handles authentication" →
one concept. "It handles authentication and profile management" → two.

### 2. Self-contained state

A concept owns all the state it needs to operate. It never reads another
concept's state directly. If you need another concept's data, you either
(a) accept it as an input parameter from the sync that called you, or
(b) do a concept-state read in the sync's `where` clause.

### 3. Polymorphic by default

Concepts use opaque type parameters and identifiers. `Password` takes a
`[UserId]` — it doesn't know or care what a `User` is. `Comment` takes a
`[TargetId]` — it attaches to a post, an article, a profile, whatever.
If your concept imports another concept's types, you're doing it wrong.

### 4. Small enough for one context window

A concept spec (plus the syncs that reference it) should fit in one LLM
context window. If an agent needs to load other concepts to understand
this one, the concept is too large or too entangled.

### 5. Not a sync

If the thing you're modeling is purely a coordination rule ("when X
completes, then Y"), it's a sync (Stage 03), not a concept. Concepts
do things. Syncs connect things.

```
✅ Concept: Article — creates, reads, updates, deletes articles
✅ Sync: when Article/create => [ Created ] then Notification/notify [ to: ?user ]
❌ Concept: ArticleCreationNotifier (this is just a sync)
```

### 6. Independent lifetime

A concept should be removable without breaking other concepts' internal
invariants. If you can delete this entire capability from the product
and the remaining concepts' state machines are still valid, it's a
proper concept boundary.

```
✅ You can remove Upvote or Tagging from an article app without
   affecting Article's ability to create, edit, or delete.
❌ If removing "password reset" breaks Password's authentication
   state machine, they should be one concept, not two.
```

### 7. Not any of these

These constructs are NOT concepts and belong elsewhere in CLAD:

| Construct | Why not a concept | Where it belongs |
|---|---|---|
| Cross-concept workflow | Coordinates multiple purposes | Sync (Stage 03) |
| Database table / DTO | No behavioral purpose | Internal concept implementation |
| API endpoint / route | Transport mechanism | Web concept + infrastructure |
| UI component / widget | Visual layout | Frontend (outside CLAD scope) |
| Pure calculation | No internal state | Helper utility in concept |
| Data structure | Passed between actions, not owned | Type parameter or payload |

### 8. State over a set, not fields of an object

A concept's state must be relations over a *set* of individuals, never a
list of one object's untyped instance variables. The subject of a relation is
an identifier type (`UserId`), not the concept's own name (`User`).

```
✅ PasswordAuth state:  passwordHash: UserId -> PasswordHash
✅ LeadLog state:       leadLog: List<LeadRecord>          (a collection)
✅ TriageQueue state:   attorneyStatus: Map<AttorneyId, Availability>  (a map)
❌ User state:          userid, username, password, email, displayname
❌ Account state:       username: Account -> String
```

The trap is a **bare field name with no type at all** — the `userid,
username, password` list models one object's instance variables, so an action
like `authenticate(username, password)` cannot say "which user?". Typed fields
in any form — a relation, a collection, a map, a subject arrow to a struct —
are fine; only the untyped list is the smell. The second smell is a relation
whose subject type is the concept's own name (`Account -> String`), which
models one object rather than a set. This is the single most common
object-oriented confusion (see Daniel Jackson, *Why concepts aren't objects*).
`verify_concept_state_relational.py` fails the Stage 02 gate on both.

## Decision flowchart for agents

When the responsibility map (Stage 01a) asks "is this a concept?",
walk each candidate through these four gates:

```
Candidate feature F
         │
    ┌────┴────┐
    │ 1. Does F maintain its own state and expose actions to
    │    modify that state?
    └────┬────┘
     No  │  Yes
         ▼
    Not a concept — helper function, payload type, or config.

         │
    ┌────┴────┐
    │ 2. Can F's purpose be stated in one sentence without "and"?
    └────┬────┘
     No  │  Yes
         ▼
    Split F into two or more concepts (F₁, F₂...).

         │
    ┌────┴────┐
    │ 3. Does F directly import or reference another concept
    │    (beyond opaque type IDs)?
    └────┬────┘
    Yes  │  No
         ▼
    Refactor: remove direct imports, use generic IDs, move
    interaction to a sync.

         │
    ┌────┴────┐
    │ 4. If we deleted F tomorrow, would the remaining concepts
    │    still function correctly?
    └────┬────┘
     No  │  Yes
         ▼
    F's state is entangled — it's not a clean concept boundary.
    Merge it with the concept it depends on, or re-split.
         │
    ✅ Valid concept. Write it up in the responsibility map.
```

## Authoring a concept (for agents)

When stage `02_concepts/` runs, the agent consults the generated catalog
(`features/_system/concepts-catalog.md`) and the responsibility map's `Origin`
column, then:

- **REUSE** (`reused:UC-XX`) — emit a binding row in
  [`concept-bindings.md`](../../templates/concept-bindings.md) only; do **not**
  author a spec copy. The canonical corpus spec is the source of truth.
- **EXTEND / NEW** — emit a binding row **and** author a proposal
  `<Name>.concept.md` using
  [`templates/concept.md`](../../templates/concept.md). On Gate 2 approval the
  proposal is promoted into the corpus via `./clad promote-concepts`.

The feature always emits `concept-bindings.md`. Stop at the gate; the human
will edit before stage `03_syncs/` runs.
