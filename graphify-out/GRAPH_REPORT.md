# Graph Report - KTDOJ  (2026-12-27)

## Corpus Check
- 266 files · ~193,904 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 2467 nodes · 6270 edges · 129 communities (89 shown, 40 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 328 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- re
- receive_packet
- RankingTests
- Machine
- Parser
- progress.py
- django_db
- problems/catalog.py
- Contests.tsx
- casefiles.py
- api
- problems/views.py
- import_worker.py
- submissions/views.py
- lucide-react
- contests/views.py
- Problem
- api
- completion.ts
- Visualize.tsx
- SolveLayout.tsx
- register
- Problem.tsx
- LearningTests
- package.json
- fail
- verification.py
- smoke
- accounts/admin.py
- ImportTests
- lessons.py
- Contest
- accounts/views.py
- prepare_tests
- RegistrationTests
- test-solve.mjs
- SuperuserOnly
- rankings/apps.py
- pack_first.py
- main.tsx
- Diagram.tsx
- claim
- RankingTests
- SubmissionFeed.tsx
- judge
- review-judge
- lucide-react
- polygon.py
- BrowserApiTests
- PresenceTests
- services
- ArrayStage.tsx
- useApi
- django_contrib_auth_models
- compilerOptions
- private.py
- environment
- useDraft.ts
- test_rankings.py
- ManagedAdmin
- Profile.tsx
- healthcheck
- build
- judge.yml
- health.py
- playwright-core
- importer
- react
- init.yml
- CTraceTests
- Studio
- Editor.tsx
- backend
- Snippets.tsx
- django_contrib
- volumes
- Demo
- HealthTests
- learning/admin.py
- Manage.tsx
- ArrayMemory.tsx
- services
- PrivateContestTests
- judge-2
- devDependencies
- ktdoj
- test-challenge.mjs
- traceSamples.ts
- test-session.mjs
- AnnouncementAdmin
- AvatarTests
- KnowledgeTests
- ProblemContent.tsx
- test-private.mjs
- kt_admin.py
- personalCompletions
- test-first-use.mjs
- test-virtual.mjs
- ProblemAdmin
- session
- RUST.py
- SnippetDialog
- Memory
- StationAdmin
- scripts
- test-limits.sh

## God Nodes (most connected - your core abstractions)
1. `fail()` - 97 edges
2. `endpoint()` - 73 edges
3. `Problem` - 54 edges
4. `api()` - 49 edges
5. `Contest` - 47 edges
6. `useApi()` - 45 edges
7. `Submission` - 44 edges
8. `react` - 42 edges
9. `ContestTests` - 40 edges
10. `RankingTests` - 39 edges

## Surprising Connections (you probably didn't know these)
- `check()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/attempt.py
- `request()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/smoke.py → backend/judge_bridge/attempt.py
- `check()` --calls--> `digest()`  [EXTRACTED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `checked_blob()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `valid_limits()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py

## Import Cycles
- None detected.

## Communities (129 total, 40 thin omitted)

### Community 0 - "re"
Cohesion: 0.06
Nodes (31): fetch(), _blocks(), flush(), finish(), _icpc(), _limits(), _math(), parse_problem() (+23 more)

### Community 1 - "receive_packet"
Cohesion: 0.06
Nodes (31): Command, Attempt, nonnegative(), TestResult, authenticate(), ProtocolError, _read_exact(), receive_packet() (+23 more)

### Community 2 - "RankingTests"
Cohesion: 0.15
Nodes (5): DecisionForm, Meta, register_entry(), scoreboard(), ContestTests

### Community 3 - "Machine"
Cohesion: 0.07
Nodes (16): CMachine, encoded_size(), Flow, Frame, Machine, Ref, trace(), check_tokens() (+8 more)

### Community 4 - "Parser"
Cohesion: 0.18
Nodes (9): Node, Parser, decode(), arguments(), lex(), flush(), Macros, significant() (+1 more)

### Community 5 - "progress.py"
Cohesion: 0.11
Nodes (23): by_topic(), catalog(), positive(), validate_units(), Assessment, Meta, Curriculum, Meta (+15 more)

### Community 6 - "django_db"
Cohesion: 0.09
Nodes (13): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+5 more)

### Community 7 - "problems/catalog.py"
Cohesion: 0.09
Nodes (26): Command, _array(), _balanced(), _basics(), _beacon(), _bus(), Exercise, _extensions() (+18 more)

### Community 8 - "Contests.tsx"
Cohesion: 0.10
Nodes (34): Back(), Badges(), Board, Cell, Clock(), tick(), clockText(), ContestDetail() (+26 more)

### Community 9 - "casefiles.py"
Cohesion: 0.14
Nodes (15): _prepare(), problem_tests(), _store(), validate_problem_tests(), _validation_errors(), blob_path(), checked_blob(), digest() (+7 more)

### Community 10 - "api"
Cohesion: 0.07
Nodes (32): api(), PageProps, Account(), submit(), AuthPage(), submit(), Passwords(), Pending (+24 more)

### Community 11 - "problems/views.py"
Cohesion: 0.08
Nodes (22): avatar(), Bookmark, Meta, Collection, Meta, ProblemPresence, Meta, Proposal (+14 more)

### Community 12 - "import_worker.py"
Cohesion: 0.14
Nodes (21): case(), detail(), details(), duplicate(), edit(), enqueue(), fingerprint(), get_item() (+13 more)

### Community 13 - "submissions/views.py"
Cohesion: 0.09
Nodes (24): ProblemRevision, Meta, active_languages(), scaled_points(), score(), Language, JudgeWorker, Run (+16 more)

### Community 14 - "lucide-react"
Cohesion: 0.08
Nodes (33): User, Avatar(), AvatarDialog, AvatarEditor(), EditorProps, PhotoProps, Robot(), AvatarDialog() (+25 more)

### Community 15 - "contests/views.py"
Cohesion: 0.12
Nodes (25): csv_text(), export(), export_permissions(), result_file(), submission_file(), controls(), group_scores(), _historical_submissions() (+17 more)

### Community 16 - "Problem"
Cohesion: 0.09
Nodes (8): Command, Audit, sections(), overview(), polygon(), Problem, Topic, AdminInterfaceTests

### Community 17 - "api"
Cohesion: 0.12
Nodes (19): useApi(), active, CaseView(), Detail(), fields, Imports(), Info, label() (+11 more)

### Community 18 - "completion.ts"
Cohesion: 0.07
Nodes (30): @codemirror/autocomplete@^6.20.4, @lezer/common@^1.5.7, bounds, collection, cppMembers, cppOptions, ordered, pyList (+22 more)

### Community 19 - "Visualize.tsx"
Cohesion: 0.15
Nodes (11): Visit, Algorithm, algorithms, Bar, errorNames, Frame, Snapshot, Step (+3 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.07
Nodes (37): ChallengeClock(), pause(), reset(), save(), start(), sync(), toggleMenu(), Clock (+29 more)

### Community 21 - "register"
Cohesion: 0.17
Nodes (6): AuditAdmin, LogAdmin, ProblemRevisionAdmin, ReadOnly, RunAdmin, SubmissionAdmin

### Community 22 - "Problem.tsx"
Cohesion: 0.07
Nodes (49): dateTime(), go(), EditorSettings(), Attempt, Batch, Code, matches(), normalize() (+41 more)

### Community 24 - "package.json"
Cohesion: 0.07
Nodes (38): dependencies, @codemirror/commands@^6.11.2, @codemirror/lang-cpp@^6.0.3, @codemirror/lang-java@^6.0.3, @codemirror/lang-python@^6.2.1, @codemirror/lang-rust@^6.0.2, @codemirror/language@^6.13.1, @codemirror/legacy-modes@^6.5.5 (+30 more)

### Community 25 - "fail"
Cohesion: 0.23
Nodes (12): Team, locked_team(), synchronize_roster(), validate_roster(), audit(), person(), team_name(), teams() (+4 more)

### Community 26 - "verification.py"
Cohesion: 0.13
Nodes (12): AccountsConfig, revoke_inactive_sessions(), PendingRegistration, RegistrationWindow, digest(), issue(), limit_registration(), limit_resend() (+4 more)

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
Cohesion: 0.07
Nodes (27): build(), codeforces(), cses(), line(), line(), vietnamese(), best(), lcs() (+19 more)

### Community 31 - "Contest"
Cohesion: 0.06
Nodes (20): Migration, ContestForm, Meta, Migration, Announcement, Contest, Meta, Entry (+12 more)

### Community 32 - "accounts/views.py"
Cohesion: 0.13
Nodes (23): encode_avatar(), Profile, clean_text(), contact_email(), fields(), password_field(), registration_name(), set_password() (+15 more)

### Community 33 - "prepare_tests"
Cohesion: 0.23
Nodes (9): check(), prepare_tests(), read_case(), snapshot(), execute(), grading_seconds(), hidden(), sample() (+1 more)

### Community 35 - "test-solve.mjs"
Cohesion: 0.10
Nodes (12): assignment, btn(), click(), cm, errors, exam, historyScopes, input (+4 more)

### Community 36 - "SuperuserOnly"
Cohesion: 0.13
Nodes (3): AccountAdmin, GrantAdmin, SuperuserOnly

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 39 - "main.tsx"
Cohesion: 0.07
Nodes (23): announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start(), normalize(), pp (+15 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.24
Nodes (14): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+6 more)

### Community 41 - "claim"
Cohesion: 0.12
Nodes (10): claim(), finish(), grading_slot(), serial_grading(), enqueue(), RequestError, ParallelQueueTests, add() (+2 more)

### Community 42 - "RankingTests"
Cohesion: 0.16
Nodes (3): ContestAdmin, finalize_contest(), RankingTests

### Community 43 - "SubmissionFeed.tsx"
Cohesion: 0.13
Nodes (28): extensionFor(), languageName(), advice, names, useResult(), Verdict(), count(), Feed (+20 more)

### Community 44 - "judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 45 - "review-judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 46 - "lucide-react"
Cohesion: 0.12
Nodes (20): clean(), Cost(), Directory(), Entry, Growth(), Lesson(), Library(), Mark (+12 more)

### Community 47 - "polygon.py"
Cohesion: 0.14
Nodes (8): _body(), _pairs(), read_package(), _paragraphs(), _parts(), _rows(), package(), PolygonTests

### Community 50 - "services"
Cohesion: 0.25
Nodes (8): command, depends_on, image, restart, volumes, judge, condition, bridge

### Community 51 - "ArrayStage.tsx"
Cohesion: 0.19
Nodes (10): Algorithm, ArrayStage(), describe(), info(), valueAt(), Item, Props, StackTray() (+2 more)

### Community 52 - "useApi"
Cohesion: 0.06
Nodes (48): Catalog(), changeList(), save(), sortBy(), CatalogItem, columns, Explore(), Item (+40 more)

### Community 54 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, jsx, lib, module, moduleResolution, noEmit, noUnusedLocals, noUnusedParameters (+5 more)

### Community 55 - "private.py"
Cohesion: 0.22
Nodes (19): announce(), cancel(), config(), create(), edit(), invite_url(), invited(), join() (+11 more)

### Community 56 - "environment"
Cohesion: 0.18
Nodes (24): environment, environment, environment, environment, DJANGO_SECRET_KEY, GMAIL_ADDRESS, GMAIL_APP_PASSWORD, IMPORT_AI_KEY (+16 more)

### Community 57 - "useDraft.ts"
Cohesion: 0.47
Nodes (9): editorLanguage(), load(), read(), useDraft(), change(), remember(), save(), update() (+1 more)

### Community 58 - "test_rankings.py"
Cohesion: 0.07
Nodes (29): Avatar, Comment, RatingBatch, RatingPolicy, _performances(), estimate(), field(), _posterior() (+21 more)

### Community 59 - "ManagedAdmin"
Cohesion: 0.16
Nodes (7): CommentAdmin, ProposalAdmin, TopicAdmin, ManagedAdmin, PreserveHistoryAdmin, PolicyAdmin, RatingAdmin

### Community 60 - "Profile.tsx"
Cohesion: 0.11
Nodes (24): Activity(), Exercise, number(), Profile(), ProfileData, Records(), stamp(), relative() (+16 more)

### Community 61 - "healthcheck"
Cohesion: 0.47
Nodes (9): healthcheck, healthcheck, interval, retries, test, timeout, healthcheck, healthcheck (+1 more)

### Community 62 - "build"
Cohesion: 0.31
Nodes (10): bridge, fixtures, build, additional_contexts, context, dockerfile, target, build (+2 more)

### Community 63 - "judge.yml"
Cohesion: 0.20
Nodes (9): compiler_output_character_limit, compiler_size_limit, compiler_time_limit, id, judge_version, problem_storage_globs, runtime, g++17 (+1 more)

### Community 65 - "playwright-core"
Cohesion: 0.14
Nodes (12): route(), fixtures, raw, failures, screens, snapshots, created, items (+4 more)

### Community 66 - "importer"
Cohesion: 0.22
Nodes (9): review-judge, command, depends_on, image, mem_limit, restart, volumes, condition (+1 more)

### Community 67 - "react"
Cohesion: 0.60
Nodes (3): checkHealth(), messages, SystemStatus()

### Community 68 - "init.yml"
Cohesion: 0.22
Nodes (8): checker, output_limit_length, output_prefix_length, test_cases, in, out, points, wall_time_factor

### Community 69 - "CTraceTests"
Cohesion: 0.12
Nodes (3): CTraceApiTests, CTraceTests, line_of()

### Community 70 - "Studio"
Cohesion: 0.43
Nodes (7): compatible(), Message(), Studio(), choose(), clear(), run(), update()

### Community 71 - "Editor.tsx"
Cohesion: 0.12
Nodes (13): configure(), defaults, DialogProps, loadMode, modes, Preferences, Props, read() (+5 more)

### Community 72 - "backend"
Cohesion: 0.29
Nodes (7): command, depends_on, image, volumes, condition, db, backend

### Community 73 - "Snippets.tsx"
Cohesion: 0.18
Nodes (17): decode(), empty, Props, read(), useSnippets(), save(), sync(), acceptedFiles (+9 more)

### Community 75 - "volumes"
Cohesion: 0.29
Nodes (6): volumes, exchange, exchange_2, postgres_data, review_exchange, testdata

### Community 76 - "Demo"
Cohesion: 0.29
Nodes (3): Demo(), simulate(), Visualize()

### Community 78 - "learning/admin.py"
Cohesion: 0.25
Nodes (4): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin

### Community 79 - "Manage.tsx"
Cohesion: 0.16
Nodes (15): AuditLog(), Directory(), duration(), icons, Item, Judge, Manage(), normalize() (+7 more)

### Community 80 - "ArrayMemory.tsx"
Cohesion: 0.33
Nodes (3): Access, Props, Value

### Community 81 - "services"
Cohesion: 0.12
Nodes (18): condition, command, depends_on, image, profiles, restart, volumes, image (+10 more)

### Community 83 - "judge-2"
Cohesion: 0.12
Nodes (16): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+8 more)

### Community 84 - "devDependencies"
Cohesion: 0.17
Nodes (12): devDependencies, playwright-core@^1.66.1, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@^6.0.0, vite@^8.0.0, @vitejs/plugin-react@^6.0.0, @types/react (+4 more)

### Community 106 - "test-challenge.mjs"
Cohesion: 0.17
Nodes (9): account, beats, btn(), click(), errors, languages, presence, submits (+1 more)

### Community 107 - "traceSamples.ts"
Cohesion: 0.33
Nodes (5): cppSamples, cSamples, languages, pythonSamples, samples

### Community 108 - "test-session.mjs"
Cohesion: 0.45
Nodes (10): away(), before(), expired(), identity(), open(), session(), sleep(), start() (+2 more)

### Community 109 - "AnnouncementAdmin"
Cohesion: 0.22
Nodes (3): AnnouncementAdmin, EntryAdmin, OfficialContestRelatedAdmin

### Community 111 - "KnowledgeTests"
Cohesion: 0.18
Nodes (8): text_preview(), can_share(), download(), info(), posts(), remove(), KnowledgePost, KnowledgeTests

### Community 112 - "ProblemContent.tsx"
Cohesion: 0.31
Nodes (5): katex@^0.19.1, cells(), compactVnoj(), splitScoring(), katex

### Community 113 - "test-private.mjs"
Cohesion: 0.19
Nodes (5): errors, host, items, player, room

### Community 114 - "kt_admin.py"
Cohesion: 0.29
Nodes (3): admin_name(), admin_results(), field_name()

### Community 115 - "personalCompletions"
Cohesion: 0.43
Nodes (7): inLiteral(), insertSnippet(), personalCompletions(), acceptPending(), exact(), option(), source()

### Community 116 - "test-first-use.mjs"
Cohesion: 0.25
Nodes (5): errors, first, sent, sum, user

### Community 117 - "test-virtual.mjs"
Cohesion: 0.29
Nodes (7): at(), detail(), empty, practice, solved, tasks, user

### Community 121 - "SnippetDialog"
Cohesion: 0.53
Nodes (5): SnippetDialog(), canLeave(), choose(), edit(), remove()

### Community 122 - "Memory"
Cohesion: 0.67
Nodes (4): ArrayMemory(), Memory(), display(), show()

### Community 125 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 849 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Problem` connect `Problem` to `RankingTests`, `progress.py`, `problems/catalog.py`, `casefiles.py`, `problems/views.py`, `import_worker.py`, `submissions/views.py`, `LearningTests`, `ImportTests`, `Contest`, `prepare_tests`, `claim`, `RankingTests`, `BrowserApiTests`, `django_contrib_auth_models`, `private.py`, `test_rankings.py`, `PrivateContestTests`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Problem` (e.g. with `duplicate()` and `overview()`) actually correct?**
  _`Problem` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.05707450444292549 - nodes in this community are weakly interconnected._
- **Why does `react` connect `lucide-react` to `Contests.tsx`, `api`, `api`, `Visualize.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `main.tsx`, `Diagram.tsx`, `SubmissionFeed.tsx`, `lucide-react`, `ArrayStage.tsx`, `useApi`, `Profile.tsx`, `react`, `Editor.tsx`, `Snippets.tsx`, `Manage.tsx`, `ArrayMemory.tsx`, `ProblemContent.tsx`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Should `receive_packet` be split into smaller, more focused modules?**
  _Cohesion score 0.06409601634320736 - nodes in this community are weakly interconnected._
- **Why does `LearningTests` connect `LearningTests` to `progress.py`, `submissions/views.py`, `Problem`, `Contest`, `django_contrib_auth_models`, `test_rankings.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._