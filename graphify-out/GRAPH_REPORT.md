# Graph Report - KTDOJ  (2026-12-26)

## Corpus Check
- 189 files · ~157,092 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 1802 nodes · 4638 edges · 96 communities (62 shown, 34 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 254 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b2740c8c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- re
- ProtocolError
- RankingTests
- Machine
- Parser
- progress.py
- django_db
- problems/catalog.py
- Contests.tsx
- casefiles.py
- useApi
- submissions/views.py
- import_worker.py
- Problem
- smoke.py
- contests/views.py
- Command
- api
- CTraceTests
- Visualize.tsx
- SolveLayout.tsx
- register
- Problem.tsx
- LearningTests
- package.json
- get_user
- verification.py
- smoke
- accounts/admin.py
- ImportTests
- lessons.py
- Entry
- accounts/views.py
- prepare_tests
- RegistrationTests
- test-solve.mjs
- SuperuserOnly
- accounts/apps.py
- pack_first.py
- useBrowserSession
- Diagram.tsx
- Station
- AnnouncementAdmin
- WireTests
- judge
- review-judge
- usePlayback
- polygon.py
- BrowserApiTests
- PresenceTests
- services
- ArrayStage.tsx
- Catalog.tsx
- Library.tsx
- compilerOptions
- worker.py
- environment
- useDraft.ts
- test_rankings.py
- RatingAdmin
- healthcheck
- build
- judge.yml
- api.py
- importer
- react
- init.yml
- Studio
- backend
- django_contrib
- volumes
- Demo
- HealthTests
- TraceApiTests
- BrowserSession
- ktdoj

## God Nodes (most connected - your core abstractions)
1. `fail()` - 79 edges
2. `endpoint()` - 56 edges
3. `Problem` - 42 edges
4. `Submission` - 38 edges
5. `api()` - 36 edges
6. `RankingTests` - 34 edges
7. `Contest` - 34 edges
8. `useApi()` - 33 edges
9. `Machine` - 32 edges
10. `LearningTests` - 31 edges

## Surprising Connections (you probably didn't know these)
- `request()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/smoke.py → backend/judge_bridge/attempt.py
- `handshake()` --calls--> `authenticate()`  [EXTRACTED]
  infrastructure/judge/smoke.py → backend/judge_bridge/protocol.py
- `dispatch()` --calls--> `receive_packet()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/protocol.py
- `grade()` --calls--> `receive_packet()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/protocol.py
- `main()` --calls--> `receive_packet()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/protocol.py

## Import Cycles
- None detected.

## Communities (96 total, 34 thin omitted)

### Community 0 - "re"
Cohesion: 0.05
Nodes (32): propose(), fetch(), _blocks(), flush(), finish(), _icpc(), _limits(), _math() (+24 more)

### Community 1 - "ProtocolError"
Cohesion: 0.18
Nodes (8): execute(), Attempt, nonnegative(), TestResult, ProtocolError, AttemptTests, case(), event()

### Community 2 - "RankingTests"
Cohesion: 0.10
Nodes (8): DecisionForm, Meta, finalize_contest(), register_entry(), scoreboard(), _placements(), ContestTests, RankingTests

### Community 3 - "Machine"
Cohesion: 0.13
Nodes (8): CMachine, encoded_size(), Flow, Frame, Machine, Ref, is_call(), is_numbers()

### Community 4 - "Parser"
Cohesion: 0.09
Nodes (16): Node, Parser, decode(), arguments(), lex(), flush(), Macros, significant() (+8 more)

### Community 5 - "progress.py"
Cohesion: 0.08
Nodes (27): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin, by_topic(), catalog(), positive(), validate_units() (+19 more)

### Community 6 - "django_db"
Cohesion: 0.10
Nodes (13): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+5 more)

### Community 7 - "problems/catalog.py"
Cohesion: 0.07
Nodes (31): Command, _array(), _balanced(), _basics(), _beacon(), _bus(), Exercise, _extensions() (+23 more)

### Community 8 - "Contests.tsx"
Cohesion: 0.10
Nodes (35): go(), Back(), Badges(), Board, Cell, Clock(), tick(), ContestDetail() (+27 more)

### Community 9 - "casefiles.py"
Cohesion: 0.13
Nodes (15): _prepare(), problem_tests(), _store(), validate_problem_tests(), _validation_errors(), score(), blob_path(), checked_blob() (+7 more)

### Community 10 - "useApi"
Cohesion: 0.09
Nodes (37): dateTime(), PageProps, useApi(), Level(), Exercise(), feedback, Learn(), send() (+29 more)

### Community 11 - "submissions/views.py"
Cohesion: 0.11
Nodes (22): Entry, Meta, authorize_entry(), Comment, Proposal, bookmark(), detail(), discussion() (+14 more)

### Community 12 - "import_worker.py"
Cohesion: 0.13
Nodes (22): case(), detail(), details(), duplicate(), edit(), enqueue(), fingerprint(), get_item() (+14 more)

### Community 13 - "Problem"
Cohesion: 0.11
Nodes (15): overview(), polygon(), Bookmark, Meta, Collection, Meta, Problem, Topic (+7 more)

### Community 14 - "smoke.py"
Cohesion: 0.30
Nodes (12): _read_exact(), receive_packet(), send_packet(), check(), finish(), grade(), handshake(), interrupt() (+4 more)

### Community 15 - "contests/views.py"
Cohesion: 0.14
Nodes (22): csv_text(), export(), export_permissions(), result_file(), submission_file(), group_scores(), individual_score(), ranking_key() (+14 more)

### Community 17 - "api"
Cohesion: 0.08
Nodes (34): api(), Account(), submit(), AuthPage(), submit(), Passwords(), Pending, Secret() (+26 more)

### Community 18 - "CTraceTests"
Cohesion: 0.12
Nodes (3): CTraceApiTests, CTraceTests, line_of()

### Community 19 - "Visualize.tsx"
Cohesion: 0.10
Nodes (21): Access, ArrayMemory(), Props, Value, cppSamples, cSamples, languages, pythonSamples (+13 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.11
Nodes (22): area, clamp(), defaults(), Desk, Divider(), coord(), move(), Layout (+14 more)

### Community 21 - "register"
Cohesion: 0.09
Nodes (11): AuditAdmin, CommentAdmin, LogAdmin, ProblemAdmin, ProblemRevisionAdmin, ProposalAdmin, ReadOnly, RunAdmin (+3 more)

### Community 22 - "Problem.tsx"
Cohesion: 0.09
Nodes (34): Attempt, Batch, Code, matches(), normalize(), Output, PreviewResults(), verdict() (+26 more)

### Community 24 - "package.json"
Cohesion: 0.07
Nodes (38): dependencies, @codemirror/lang-cpp@^6.0.3, @codemirror/lang-python@^6.2.1, @codemirror/theme-one-dark@^6.1.3, diff@^9.0.0, @fontsource/be-vietnam-pro@^5.3.1, katex@^0.19.1, lucide-react@^1.95.0 (+30 more)

### Community 25 - "get_user"
Cohesion: 0.29
Nodes (3): get_user(), session(), _start_session()

### Community 26 - "verification.py"
Cohesion: 0.20
Nodes (10): PendingRegistration, RegistrationWindow, digest(), issue(), limit_registration(), limit_resend(), resend(), reserve() (+2 more)

### Community 27 - "smoke"
Cohesion: 0.10
Nodes (19): bridge, fixtures, additional_contexts, context, dockerfile, name, services, smoke (+11 more)

### Community 28 - "accounts/admin.py"
Cohesion: 0.13
Nodes (6): AccountChangeForm, AccountCreationForm, AccountPasswordForm, _last_admin(), _revision(), identity_available()

### Community 29 - "ImportTests"
Cohesion: 0.26
Nodes (4): claim(), Command, process(), ImportTests

### Community 30 - "lessons.py"
Cohesion: 0.06
Nodes (24): codeforces(), cses(), line(), line(), vietnamese(), best(), lcs(), visit() (+16 more)

### Community 31 - "Entry"
Cohesion: 0.20
Nodes (17): presence(), collections(), Team, locked_team(), synchronize_roster(), validate_roster(), audit(), person() (+9 more)

### Community 32 - "accounts/views.py"
Cohesion: 0.15
Nodes (19): Profile, clean_text(), contact_email(), fields(), password_field(), registration_name(), set_password(), throttle() (+11 more)

### Community 33 - "prepare_tests"
Cohesion: 0.13
Nodes (13): prepare_tests(), read_case(), ProblemRevision, Meta, snapshot(), grading_seconds(), hidden(), package() (+5 more)

### Community 35 - "test-solve.mjs"
Cohesion: 0.08
Nodes (22): playwright-core@^1.66.1, errors, away(), before(), expired(), identity(), open(), session() (+14 more)

### Community 36 - "SuperuserOnly"
Cohesion: 0.13
Nodes (3): AccountAdmin, GrantAdmin, SuperuserOnly

### Community 37 - "accounts/apps.py"
Cohesion: 0.18
Nodes (3): AccountsConfig, revoke_inactive_sessions(), RankingsConfig

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 39 - "useBrowserSession"
Cohesion: 0.17
Nodes (12): User, announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start(), App() (+4 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.24
Nodes (14): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+6 more)

### Community 41 - "Station"
Cohesion: 0.31
Nodes (4): claim(), Command, finish(), Station

### Community 42 - "AnnouncementAdmin"
Cohesion: 0.16
Nodes (4): AnnouncementAdmin, ContestAdmin, EntryAdmin, PreserveHistoryAdmin

### Community 44 - "judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 45 - "review-judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 46 - "usePlayback"
Cohesion: 0.18
Nodes (9): Workbench(), Controls(), Player, Source(), usePlayback(), display(), toggle(), Visit (+1 more)

### Community 47 - "polygon.py"
Cohesion: 0.28
Nodes (3): _body(), _pairs(), read_package()

### Community 50 - "services"
Cohesion: 0.20
Nodes (10): condition, command, depends_on, image, restart, volumes, backend, judge (+2 more)

### Community 51 - "ArrayStage.tsx"
Cohesion: 0.19
Nodes (10): Algorithm, ArrayStage(), describe(), info(), valueAt(), Item, Props, StackTray() (+2 more)

### Community 52 - "Catalog.tsx"
Cohesion: 0.18
Nodes (11): Catalog(), changeList(), save(), sortBy(), columns, Item, levels, normal() (+3 more)

### Community 53 - "Library.tsx"
Cohesion: 0.21
Nodes (11): clean(), Cost(), Directory(), Entry, Growth(), Lesson(), Library(), Mark (+3 more)

### Community 54 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, jsx, lib, module, moduleResolution, noEmit, noUnusedLocals, noUnusedParameters (+5 more)

### Community 55 - "worker.py"
Cohesion: 0.19
Nodes (7): check(), authenticate(), local_judge(), dispatch(), grade(), main(), prepare()

### Community 56 - "environment"
Cohesion: 0.19
Nodes (18): environment, environment, environment, DJANGO_SECRET_KEY, GMAIL_ADDRESS, GMAIL_APP_PASSWORD, IMPORT_AI_KEY, IMPORT_AI_MODEL (+10 more)

### Community 57 - "useDraft.ts"
Cohesion: 0.29
Nodes (11): Draft, load(), read(), starters, unsavedInTab, useDraft(), change(), remember() (+3 more)

### Community 58 - "test_rankings.py"
Cohesion: 0.08
Nodes (21): Migration, ContestForm, Meta, Announcement, Contest, Meta, validate_problems(), seed_contests() (+13 more)

### Community 61 - "healthcheck"
Cohesion: 0.50
Nodes (8): healthcheck, healthcheck, interval, retries, test, timeout, healthcheck, healthcheck

### Community 62 - "build"
Cohesion: 0.22
Nodes (13): bridge, fixtures, build, additional_contexts, context, dockerfile, target, build (+5 more)

### Community 63 - "judge.yml"
Cohesion: 0.20
Nodes (9): compiler_output_character_limit, compiler_size_limit, compiler_time_limit, id, judge_version, problem_storage_globs, runtime, g++17 (+1 more)

### Community 66 - "importer"
Cohesion: 0.22
Nodes (9): review-judge, command, depends_on, image, mem_limit, restart, volumes, condition (+1 more)

### Community 67 - "react"
Cohesion: 0.60
Nodes (3): checkHealth(), messages, SystemStatus()

### Community 68 - "init.yml"
Cohesion: 0.22
Nodes (8): checker, output_limit_length, output_prefix_length, test_cases, in, out, points, wall_time_factor

### Community 70 - "Studio"
Cohesion: 0.39
Nodes (8): compatible(), Message(), Replay(), Studio(), choose(), clear(), run(), update()

### Community 72 - "backend"
Cohesion: 0.29
Nodes (7): command, depends_on, image, volumes, condition, db, backend

### Community 75 - "volumes"
Cohesion: 0.20
Nodes (9): image, volumes, services, db, volumes, exchange, postgres_data, review_exchange (+1 more)

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 584 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Machine` connect `Machine` to `Parser`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Problem` (e.g. with `duplicate()` and `overview()`) actually correct?**
  _`Problem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.05365686944634313 - nodes in this community are weakly interconnected._
- **Why does `RankingTests` connect `RankingTests` to `submissions/views.py`, `Problem`, `Entry`, `Station`, `test_rankings.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Submission` (e.g. with `overview()` and `visible_submissions()`) actually correct?**
  _`Submission` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `RankingTests` be split into smaller, more focused modules?**
  _Cohesion score 0.09724238026124818 - nodes in this community are weakly interconnected._