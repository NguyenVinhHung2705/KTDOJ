# Graph Report - KTDOJ  (2026-12-27)

## Corpus Check
- 266 files · ~192,544 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 2459 nodes · 6238 edges · 131 communities (85 shown, 46 thin omitted)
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
- react
- problems/views.py
- import_worker.py
- Problem
- lucide-react
- contests/views.py
- django_db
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
- accounts/apps.py
- pack_first.py
- main.tsx
- Diagram.tsx
- claim
- AnnouncementAdmin
- SubmissionFeed.tsx
- judge
- review-judge
- usePlayback
- polygon.py
- BrowserApiTests
- PresenceTests
- services
- ArrayStage.tsx
- useApi
- Library.tsx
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
- api.py
- playwright-core
- importer
- react
- init.yml
- PrivateContest.tsx
- Studio
- Editor.tsx
- backend
- Snippets.tsx
- django_contrib
- volumes
- Demo
- HealthTests
- TraceApiTests
- Manage.tsx
- BrowserSession
- services
- PrivateContestTests
- judge-2
- devDependencies
- ktdoj
- test-challenge.mjs
- DocumentReader.tsx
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
- AdminInterfaceTests
- RUST.py
- SnippetDialog
- SubmissionAdmin
- StationAdmin
- sections
- scripts
- test-limits.sh
- Language

## God Nodes (most connected - your core abstractions)
1. `fail()` - 97 edges
2. `endpoint()` - 73 edges
3. `Problem` - 54 edges
4. `api()` - 49 edges
5. `Contest` - 47 edges
6. `useApi()` - 45 edges
7. `Submission` - 44 edges
8. `react` - 42 edges
9. `RankingTests` - 39 edges
10. `ContestTests` - 37 edges

## Surprising Connections (you probably didn't know these)
- `check()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/attempt.py
- `request()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/smoke.py → backend/judge_bridge/attempt.py
- `dispatch()` --calls--> `valid_limits()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `check()` --calls--> `digest()`  [EXTRACTED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/cases.py
- `prepare()` --calls--> `digest()`  [EXTRACTED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py

## Import Cycles
- None detected.

## Communities (131 total, 46 thin omitted)

### Community 0 - "re"
Cohesion: 0.06
Nodes (31): fetch(), _blocks(), flush(), finish(), _icpc(), _limits(), _math(), parse_problem() (+23 more)

### Community 1 - "receive_packet"
Cohesion: 0.07
Nodes (32): Command, Attempt, nonnegative(), TestResult, authenticate(), ProtocolError, _read_exact(), receive_packet() (+24 more)

### Community 2 - "RankingTests"
Cohesion: 0.09
Nodes (7): DecisionForm, Meta, finalize_contest(), register_entry(), scoreboard(), ContestTests, RankingTests

### Community 3 - "Machine"
Cohesion: 0.13
Nodes (8): CMachine, encoded_size(), Flow, Frame, Machine, Ref, is_call(), is_numbers()

### Community 4 - "Parser"
Cohesion: 0.06
Nodes (19): Node, Parser, decode(), arguments(), lex(), flush(), Macros, significant() (+11 more)

### Community 5 - "progress.py"
Cohesion: 0.08
Nodes (27): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin, by_topic(), catalog(), positive(), validate_units() (+19 more)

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
Cohesion: 0.17
Nodes (14): _prepare(), problem_tests(), _store(), validate_problem_tests(), _validation_errors(), blob_path(), checked_blob(), digest() (+6 more)

### Community 10 - "react"
Cohesion: 0.15
Nodes (13): dateTime(), PageProps, Post, Props, normalize(), pp, Rankings(), states (+5 more)

### Community 11 - "problems/views.py"
Cohesion: 0.09
Nodes (17): avatar(), Avatar, Bookmark, Meta, Collection, Meta, ProblemPresence, Meta (+9 more)

### Community 12 - "import_worker.py"
Cohesion: 0.15
Nodes (22): case(), detail(), details(), duplicate(), edit(), enqueue(), fingerprint(), get_item() (+14 more)

### Community 13 - "Problem"
Cohesion: 0.08
Nodes (27): overview(), authorize_entry(), Problem, ProblemRevision, Meta, Topic, active_languages(), score() (+19 more)

### Community 14 - "lucide-react"
Cohesion: 0.08
Nodes (32): User, Avatar(), AvatarDialog, AvatarEditor(), EditorProps, PhotoProps, Robot(), AvatarDialog() (+24 more)

### Community 15 - "contests/views.py"
Cohesion: 0.12
Nodes (21): csv_text(), export(), export_permissions(), result_file(), submission_file(), group_scores(), _historical_submissions(), individual_score() (+13 more)

### Community 16 - "django_db"
Cohesion: 0.06
Nodes (13): Migration, Migration, Command, Audit, Migration, Comment, Migration, Migration (+5 more)

### Community 17 - "api"
Cohesion: 0.08
Nodes (30): api(), active, CaseView(), Detail(), enqueue(), send(), fields, Imports() (+22 more)

### Community 18 - "completion.ts"
Cohesion: 0.08
Nodes (28): @lezer/common@^1.5.7, bounds, collection, cppMembers, cppOptions, ordered, pyList, pyMembers (+20 more)

### Community 19 - "Visualize.tsx"
Cohesion: 0.09
Nodes (22): Access, ArrayMemory(), Props, Value, cppSamples, cSamples, languages, pythonSamples (+14 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.07
Nodes (37): ChallengeClock(), pause(), reset(), save(), start(), sync(), toggleMenu(), Clock (+29 more)

### Community 21 - "register"
Cohesion: 0.24
Nodes (6): AuditAdmin, LogAdmin, ProblemRevisionAdmin, ReadOnly, RunAdmin, TopicAdmin

### Community 22 - "Problem.tsx"
Cohesion: 0.07
Nodes (46): go(), EditorSettings(), Attempt, Batch, Code, matches(), normalize(), Output (+38 more)

### Community 24 - "package.json"
Cohesion: 0.08
Nodes (36): dependencies, @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, @codemirror/lang-cpp@^6.0.3, @codemirror/lang-java@^6.0.3, @codemirror/lang-python@^6.2.1, @codemirror/lang-rust@^6.0.2, @codemirror/language@^6.13.1 (+28 more)

### Community 25 - "fail"
Cohesion: 0.13
Nodes (29): presence(), session(), polygon(), mine(), entry_info(), register(), virtual(), text_preview() (+21 more)

### Community 26 - "verification.py"
Cohesion: 0.18
Nodes (11): PendingRegistration, RegistrationWindow, fields(), digest(), issue(), limit_registration(), limit_resend(), resend() (+3 more)

### Community 27 - "smoke"
Cohesion: 0.10
Nodes (19): bridge, fixtures, additional_contexts, context, dockerfile, name, services, smoke (+11 more)

### Community 28 - "accounts/admin.py"
Cohesion: 0.14
Nodes (5): AccountChangeForm, AccountCreationForm, AccountPasswordForm, _last_admin(), _revision()

### Community 29 - "ImportTests"
Cohesion: 0.26
Nodes (4): claim(), Command, process(), ImportTests

### Community 30 - "lessons.py"
Cohesion: 0.06
Nodes (25): build(), codeforces(), cses(), line(), line(), vietnamese(), best(), lcs() (+17 more)

### Community 31 - "Contest"
Cohesion: 0.09
Nodes (17): ContestForm, Meta, Announcement, Contest, Meta, Entry, Meta, validate_problems() (+9 more)

### Community 32 - "accounts/views.py"
Cohesion: 0.11
Nodes (23): encode_avatar(), Profile, clean_text(), contact_email(), identity_available(), password_field(), registration_name(), set_password() (+15 more)

### Community 33 - "prepare_tests"
Cohesion: 0.24
Nodes (8): prepare_tests(), read_case(), snapshot(), execute(), grading_seconds(), hidden(), sample(), StorageTests

### Community 35 - "test-solve.mjs"
Cohesion: 0.10
Nodes (12): assignment, btn(), click(), cm, errors, exam, historyScopes, input (+4 more)

### Community 36 - "SuperuserOnly"
Cohesion: 0.13
Nodes (3): AccountAdmin, GrantAdmin, SuperuserOnly

### Community 37 - "accounts/apps.py"
Cohesion: 0.18
Nodes (3): AccountsConfig, revoke_inactive_sessions(), RankingsConfig

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 39 - "main.tsx"
Cohesion: 0.07
Nodes (29): announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start(), Account(), submit() (+21 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.27
Nodes (13): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+5 more)

### Community 41 - "claim"
Cohesion: 0.14
Nodes (9): claim(), finish(), grading_slot(), serial_grading(), enqueue(), ParallelQueueTests, add(), slot() (+1 more)

### Community 43 - "SubmissionFeed.tsx"
Cohesion: 0.13
Nodes (29): extensionFor(), languageName(), Submissions(), advice, names, useResult(), Verdict(), count() (+21 more)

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
Cohesion: 0.13
Nodes (9): _body(), _pairs(), read_package(), _paragraphs(), _parts(), _rows(), package(), PolygonTests (+1 more)

### Community 50 - "services"
Cohesion: 0.25
Nodes (8): command, depends_on, image, restart, volumes, judge, condition, bridge

### Community 51 - "ArrayStage.tsx"
Cohesion: 0.19
Nodes (10): Algorithm, ArrayStage(), describe(), info(), valueAt(), Item, Props, StackTray() (+2 more)

### Community 52 - "useApi"
Cohesion: 0.09
Nodes (26): useApi(), Catalog(), changeList(), save(), sortBy(), CatalogItem, columns, Explore() (+18 more)

### Community 53 - "Library.tsx"
Cohesion: 0.19
Nodes (12): clean(), Cost(), Directory(), Entry, Frame, Growth(), Lesson(), Library() (+4 more)

### Community 54 - "compilerOptions"
Cohesion: 0.14
Nodes (13): compilerOptions, jsx, lib, module, moduleResolution, noEmit, noUnusedLocals, noUnusedParameters (+5 more)

### Community 55 - "private.py"
Cohesion: 0.19
Nodes (16): announce(), cancel(), config(), controls(), create(), edit(), invite_url(), invited() (+8 more)

### Community 56 - "environment"
Cohesion: 0.18
Nodes (24): environment, environment, environment, environment, DJANGO_SECRET_KEY, GMAIL_ADDRESS, GMAIL_APP_PASSWORD, IMPORT_AI_KEY (+16 more)

### Community 57 - "useDraft.ts"
Cohesion: 0.47
Nodes (9): editorLanguage(), load(), read(), useDraft(), change(), remember(), save(), update() (+1 more)

### Community 58 - "test_rankings.py"
Cohesion: 0.08
Nodes (25): RatingBatch, RatingPolicy, _performances(), estimate(), field(), _posterior(), rating_name(), recalculate_ratings() (+17 more)

### Community 59 - "ManagedAdmin"
Cohesion: 0.22
Nodes (5): CommentAdmin, ProposalAdmin, ManagedAdmin, PolicyAdmin, RatingAdmin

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

### Community 69 - "PrivateContest.tsx"
Cohesion: 0.13
Nodes (21): Config, Controls, Editor(), move(), save(), update(), EditorPage(), initial (+13 more)

### Community 70 - "Studio"
Cohesion: 0.39
Nodes (8): compatible(), Message(), Replay(), Studio(), choose(), clear(), run(), update()

### Community 71 - "Editor.tsx"
Cohesion: 0.11
Nodes (14): configure(), defaults, DialogProps, loadMode, modes, Preferences, Props, read() (+6 more)

### Community 72 - "backend"
Cohesion: 0.29
Nodes (7): command, depends_on, image, volumes, condition, db, backend

### Community 73 - "Snippets.tsx"
Cohesion: 0.18
Nodes (17): decode(), empty, Props, read(), useSnippets(), save(), sync(), acceptedFiles (+9 more)

### Community 75 - "volumes"
Cohesion: 0.29
Nodes (6): volumes, exchange, exchange_2, postgres_data, review_exchange, testdata

### Community 79 - "Manage.tsx"
Cohesion: 0.15
Nodes (16): AuditLog(), Directory(), duration(), icons, Item, Judge, Manage(), normalize() (+8 more)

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

### Community 107 - "DocumentReader.tsx"
Cohesion: 0.24
Nodes (8): pdfjs-dist@^6.5.438, Attachment(), DocumentFile, DownloadFile(), PdfPages(), Reader(), load(), pdfjs-dist

### Community 108 - "test-session.mjs"
Cohesion: 0.45
Nodes (10): away(), before(), expired(), identity(), open(), session(), sleep(), start() (+2 more)

### Community 109 - "AnnouncementAdmin"
Cohesion: 0.22
Nodes (3): AnnouncementAdmin, EntryAdmin, OfficialContestRelatedAdmin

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

### Community 125 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 847 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Problem` connect `Problem` to `RankingTests`, `progress.py`, `problems/catalog.py`, `casefiles.py`, `problems/views.py`, `import_worker.py`, `django_db`, `LearningTests`, `fail`, `ImportTests`, `Contest`, `prepare_tests`, `claim`, `BrowserApiTests`, `private.py`, `test_rankings.py`, `PrivateContestTests`, `AdminInterfaceTests`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `Problem` (e.g. with `duplicate()` and `overview()`) actually correct?**
  _`Problem` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.05775803144224197 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `Contests.tsx`, `lucide-react`, `api`, `Visualize.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `main.tsx`, `Diagram.tsx`, `SubmissionFeed.tsx`, `usePlayback`, `ArrayStage.tsx`, `useApi`, `Library.tsx`, `Profile.tsx`, `react`, `PrivateContest.tsx`, `Editor.tsx`, `Snippets.tsx`, `Manage.tsx`, `DocumentReader.tsx`, `ProblemContent.tsx`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `receive_packet` be split into smaller, more focused modules?**
  _Cohesion score 0.06621067031463748 - nodes in this community are weakly interconnected._
- **Why does `fail()` connect `fail` to `RankingTests`, `progress.py`, `problems/views.py`, `import_worker.py`, `Problem`, `contests/views.py`, `verification.py`, `lessons.py`, `Contest`, `accounts/views.py`, `claim`, `polygon.py`, `private.py`, `api.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._