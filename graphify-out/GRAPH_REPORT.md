# Graph Report - KTDOJ  (2026-12-28)

## Corpus Check
- 344 files · ~255,189 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 3240 nodes · 9029 edges · 150 communities (99 shown, 51 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 428 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c1b2a6a7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- verification.py
- Workspace.tsx
- TraceScene.tsx
- RankingTests
- Problem
- LearningTests
- test_rankings.py
- problems/catalog.py
- Contests.tsx
- react
- CMachine
- test_case_storage.py
- completion.ts
- Problem
- cases.py
- utils.ts
- BrowserApiTests
- api
- django_db
- GlobalTools.tsx
- SolveLayout.tsx
- register
- Problem.tsx
- proposals.py
- package.json
- accounts/admin.py
- traceSamples.ts
- smoke
- Filters.tsx
- process
- imports.py
- re
- scoring.py
- api.py
- Parser
- test-solve.mjs
- AccountAdmin
- progress.py
- pack_first.py
- RegistrationTests
- Diagram.tsx
- lessons.py
- test-virtual.mjs
- fail
- judge
- review-judge
- Catalog.tsx
- Problem
- receive_packet
- PresenceTests
- services
- ArrayStage.tsx
- PrivateContestTests
- test-session.mjs
- compilerOptions
- test-first-use.mjs
- environment
- main.tsx
- endpoint
- playwright-core
- vietnamese
- healthcheck
- build
- judge.yml
- RUST.py
- ImportAISettingsTests
- importer
- react
- init.yml
- Visualize.tsx
- components.json
- test-learn.mjs
- backend
- Contest
- test-private.mjs
- services
- Users.tsx
- HealthTests
- devDependencies
- PdfReader.tsx
- recipes.py
- test-library.mjs
- Confirm.tsx
- test_c_visualization.py
- PilotTests
- personalCompletions
- ktdoj
- sortTimeline
- import_ai.py
- KnowledgeTests
- test-challenge.mjs
- test-visual-studio.mjs
- trace
- avatars.py
- cn
- resources.py
- AdminInterfaceTests
- extraCompletion.ts
- learning/admin.py
- imports.py
- CTraceTests
- next-themes
- ProblemAdmin
- polygon.py
- kt_admin.py
- Props
- test-navigation.mjs
- Profile.tsx
- model_catalog.py
- freeze
- ContestAdmin
- polygon.py
- _extensions
- judge-2
- RatingAdmin
- StationAdmin
- TraceApiTests
- SystemStatus.tsx
- Annotate
- test-limits.sh
- AutoSourceAdmin
- import_worker.py
- ManagedAdmin
- Props
- freeze

## God Nodes (most connected - your core abstractions)
1. `fail()` - 113 edges
2. `cn()` - 95 edges
3. `endpoint()` - 84 edges
4. `react` - 78 edges
5. `api()` - 70 edges
6. `Button()` - 63 edges
7. `Problem` - 60 edges
8. `lucide-react` - 54 edges
9. `Contest` - 51 edges
10. `useApi()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `dispatch()` --calls--> `valid_limits()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `checked_blob()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `check()` --calls--> `digest()`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/cases.py
- `grade()` --calls--> `grading_seconds()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `check()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/attempt.py

## Import Cycles
- 2-file cycle: `frontend/src/features/admin/RecordEditor.tsx -> frontend/src/features/admin/Workspace.tsx -> frontend/src/features/admin/RecordEditor.tsx`

## Communities (150 total, 51 thin omitted)

### Community 0 - "verification.py"
Cohesion: 0.15
Nodes (12): AccountsConfig, revoke_inactive_sessions(), PendingRegistration, RegistrationWindow, digest(), issue(), limit_registration(), limit_resend() (+4 more)

### Community 1 - "Workspace.tsx"
Cohesion: 0.09
Nodes (31): Modal(), Props, Table(), TableBody(), TableCell(), TableHead(), TableHeader(), TableRow() (+23 more)

### Community 2 - "TraceScene.tsx"
Cohesion: 0.08
Nodes (42): ArrayProps, Bits(), Board, Calls(), Cells(), CharacterGrid(), Euclid(), Grid() (+34 more)

### Community 3 - "RankingTests"
Cohesion: 0.09
Nodes (7): DecisionForm, Meta, finalize_contest(), register_entry(), scoreboard(), ContestTests, RankingTests

### Community 4 - "Problem"
Cohesion: 0.07
Nodes (6): ImportAIConfig, Topic, RankingsConfig, ReviewSocketTests, RevisionTests, StorageMixin

### Community 5 - "LearningTests"
Cohesion: 0.10
Nodes (18): positive(), Assessment, Meta, Plan, explanation(), ordered_topics(), plan_info(), proposal() (+10 more)

### Community 6 - "test_rankings.py"
Cohesion: 0.08
Nodes (23): RatingBatch, RatingPolicy, _performances(), estimate(), field(), _posterior(), rating_name(), recalculate_ratings() (+15 more)

### Community 7 - "problems/catalog.py"
Cohesion: 0.14
Nodes (18): _array(), _balanced(), _basics(), _beacon(), _bus(), Exercise, _frames(), _labels() (+10 more)

### Community 8 - "Contests.tsx"
Cohesion: 0.10
Nodes (35): Back(), Badges(), Board, Cell, Clock(), tick(), clockText(), ContestDetail() (+27 more)

### Community 9 - "react"
Cohesion: 0.06
Nodes (51): dateTime(), FormError, PageProps, Button(), buttonVariants, Input(), NativeSelect(), Textarea() (+43 more)

### Community 10 - "CMachine"
Cohesion: 0.07
Nodes (11): CMachine, Cursor, VectorRanges, encoded_size(), Flow, Frame, Machine, Ref (+3 more)

### Community 11 - "test_case_storage.py"
Cohesion: 0.26
Nodes (6): prepare_tests(), read_case(), snapshot(), hidden(), sample(), StorageTests

### Community 12 - "completion.ts"
Cohesion: 0.09
Nodes (20): @codemirror/autocomplete@^6.20.4, @codemirror/commands@^6.11.2, bounds, collection, cppMembers, cppOptions, ordered, pyList (+12 more)

### Community 13 - "Problem"
Cohesion: 0.10
Nodes (7): Command, Audit, matches(), search(), overview(), polygon(), Problem

### Community 14 - "cases.py"
Cohesion: 0.14
Nodes (15): _prepare(), problem_tests(), _store(), validate_problem_tests(), _validation_errors(), blob_path(), checked_blob(), digest() (+7 more)

### Community 15 - "utils.ts"
Cohesion: 0.12
Nodes (13): Badge(), badgeVariants, Checkbox(), Progress(), Separator(), Switch(), TooltipContent(), TooltipProvider() (+5 more)

### Community 17 - "api"
Cohesion: 0.05
Nodes (60): api(), go(), RecordForm(), submit(), notify(), AISettings, ImportAISettings(), save() (+52 more)

### Community 18 - "django_db"
Cohesion: 0.05
Nodes (29): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+21 more)

### Community 19 - "GlobalTools.tsx"
Cohesion: 0.14
Nodes (25): fold(), TopicPicker(), fold(), GlobalTools(), Link, Results, SearchBox(), ThemeSwitch() (+17 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.08
Nodes (34): ChallengeClock(), pause(), reset(), save(), start(), sync(), toggleMenu(), elapsedAt() (+26 more)

### Community 21 - "register"
Cohesion: 0.27
Nodes (5): AuditAdmin, LogAdmin, ProblemRevisionAdmin, ReadOnly, RunAdmin

### Community 22 - "Problem.tsx"
Cohesion: 0.04
Nodes (83): ask(), apply(), defaults, DialogProps, EditorSettings(), loadMode, modes, Preferences (+75 more)

### Community 23 - "proposals.py"
Cohesion: 0.19
Nodes (14): edited(), program(), scoring(), apply_proposal(), configured(), decode_reply(), messages(), needs_tests() (+6 more)

### Community 24 - "package.json"
Cohesion: 0.05
Nodes (49): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, cmdk@^1.1.1, @codemirror/lang-java@^6.0.3, @codemirror/lang-rust@^6.0.2, @codemirror/language@^6.13.1, @codemirror/legacy-modes@^6.5.5 (+41 more)

### Community 25 - "accounts/admin.py"
Cohesion: 0.13
Nodes (5): AccountChangeForm, AccountCreationForm, AccountPasswordForm, _last_admin(), _revision()

### Community 26 - "traceSamples.ts"
Cohesion: 0.20
Nodes (9): @codemirror/lang-cpp@^6.0.3, @codemirror/lang-python@^6.2.1, cppSamples, cSamples, languages, pythonSamples, samples, @codemirror/lang-cpp (+1 more)

### Community 27 - "smoke"
Cohesion: 0.10
Nodes (19): bridge, fixtures, additional_contexts, context, dockerfile, name, services, smoke (+11 more)

### Community 28 - "Filters.tsx"
Cohesion: 0.14
Nodes (21): FilterPanel(), MobileFilters(), narrow, Panel, subscribe(), useNarrow(), Popover(), PopoverContent() (+13 more)

### Community 29 - "process"
Cohesion: 0.06
Nodes (27): claim_page(), control(), crawls(), recent(), require_admin(), scan(), selected_job(), enqueue() (+19 more)

### Community 30 - "imports.py"
Cohesion: 0.31
Nodes (10): case(), detail(), details(), edit(), get_item(), log(), summary(), assign_groups() (+2 more)

### Community 31 - "re"
Cohesion: 0.06
Nodes (33): _editorials(), fetch(), _blocks(), flush(), finish(), _icpc(), _limits(), _math() (+25 more)

### Community 32 - "scoring.py"
Cohesion: 0.11
Nodes (25): csv_text(), export(), export_permissions(), result_file(), submission_file(), controls(), group_scores(), _historical_submissions() (+17 more)

### Community 33 - "api.py"
Cohesion: 0.12
Nodes (3): SubmissionAdmin, BrowserSession, RequestError

### Community 34 - "Parser"
Cohesion: 0.11
Nodes (18): container_type(), Node, Parser, decode(), arguments(), extend_at(), lex(), flush() (+10 more)

### Community 35 - "test-solve.mjs"
Cohesion: 0.10
Nodes (12): assignment, btn(), click(), cm, errors, exam, historyScopes, input (+4 more)

### Community 36 - "AccountAdmin"
Cohesion: 0.13
Nodes (3): AccountAdmin, GrantAdmin, SuperuserOnly

### Community 37 - "progress.py"
Cohesion: 0.17
Nodes (7): Command, by_topic(), catalog(), validate_units(), Curriculum, Meta, seed_learning()

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.24
Nodes (14): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+6 more)

### Community 41 - "lessons.py"
Cohesion: 0.16
Nodes (16): check(), example(), Limit, random_input(), simulate(), source(), spec_for(), catalog() (+8 more)

### Community 42 - "test-virtual.mjs"
Cohesion: 0.29
Nodes (7): at(), detail(), empty, practice, solved, tasks, user

### Community 43 - "fail"
Cohesion: 0.15
Nodes (23): encode_avatar(), Profile, clean_text(), contact_email(), fields(), identity_available(), password_field(), registration_name() (+15 more)

### Community 44 - "judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 45 - "review-judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 46 - "Catalog.tsx"
Cohesion: 0.05
Nodes (61): Catalog(), changeList(), save(), sortBy(), CatalogItem, columns, Explore(), Item (+53 more)

### Community 47 - "Problem"
Cohesion: 0.12
Nodes (24): Comment, Bookmark, Meta, Collection, Meta, ProblemPresence, Meta, ProblemRevision (+16 more)

### Community 48 - "receive_packet"
Cohesion: 0.07
Nodes (32): Command, execute(), Attempt, nonnegative(), TestResult, authenticate(), ProtocolError, _read_exact() (+24 more)

### Community 50 - "services"
Cohesion: 0.25
Nodes (8): command, depends_on, image, restart, volumes, judge, condition, bridge

### Community 51 - "ArrayStage.tsx"
Cohesion: 0.19
Nodes (10): Algorithm, ArrayStage(), describe(), info(), valueAt(), Item, Props, StackTray() (+2 more)

### Community 53 - "test-session.mjs"
Cohesion: 0.45
Nodes (10): away(), before(), expired(), identity(), open(), session(), sleep(), start() (+2 more)

### Community 54 - "compilerOptions"
Cohesion: 0.13
Nodes (14): compilerOptions, jsx, lib, module, moduleResolution, noEmit, noUnusedLocals, noUnusedParameters (+6 more)

### Community 55 - "test-first-use.mjs"
Cohesion: 0.25
Nodes (5): errors, first, sent, sum, user

### Community 56 - "environment"
Cohesion: 0.16
Nodes (26): environment, environment, environment, environment, DJANGO_SECRET_KEY, GMAIL_ADDRESS, GMAIL_APP_PASSWORD, IMPORT_AI_ALLOWED_MODELS (+18 more)

### Community 57 - "main.tsx"
Cohesion: 0.07
Nodes (30): announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start(), Account(), submit() (+22 more)

### Community 58 - "endpoint"
Cohesion: 0.15
Nodes (14): logout(), presence(), session(), announce(), cancel(), open_room(), remove(), register() (+6 more)

### Community 59 - "playwright-core"
Cohesion: 0.16
Nodes (9): errors, fixtures, raw, created, items, titles, user, verdicts (+1 more)

### Community 60 - "vietnamese"
Cohesion: 0.18
Nodes (6): counting(), line(), vietnamese(), best(), lcs(), visit()

### Community 61 - "healthcheck"
Cohesion: 0.47
Nodes (9): healthcheck, healthcheck, interval, retries, test, timeout, healthcheck, healthcheck (+1 more)

### Community 62 - "build"
Cohesion: 0.31
Nodes (10): bridge, fixtures, build, additional_contexts, context, dockerfile, target, build (+2 more)

### Community 63 - "judge.yml"
Cohesion: 0.20
Nodes (9): compiler_output_character_limit, compiler_size_limit, compiler_time_limit, id, judge_version, problem_storage_globs, runtime, g++17 (+1 more)

### Community 65 - "ImportAISettingsTests"
Cohesion: 0.19
Nodes (6): ask(), choose(), current(), chat(), credentials(), ImportAISettingsTests

### Community 66 - "importer"
Cohesion: 0.12
Nodes (17): condition, depends_on, backend, judge-2, review-judge, command, depends_on, image (+9 more)

### Community 67 - "react"
Cohesion: 0.08
Nodes (41): extensionFor(), Attempt, Batch, Code, matches(), normalize(), Output, PreviewResults() (+33 more)

### Community 68 - "init.yml"
Cohesion: 0.22
Nodes (8): checker, output_limit_length, output_prefix_length, test_cases, in, out, points, wall_time_factor

### Community 69 - "Visualize.tsx"
Cohesion: 0.05
Nodes (46): useApi(), Access, ArrayMemory(), Props, Value, CompareSort(), Race(), clean() (+38 more)

### Community 70 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 71 - "test-learn.mjs"
Cohesion: 0.14
Nodes (8): actions, assessment, course, errors, gcd, last, sum, units

### Community 72 - "backend"
Cohesion: 0.29
Nodes (7): command, depends_on, image, volumes, condition, db, backend

### Community 73 - "Contest"
Cohesion: 0.06
Nodes (34): AnnouncementAdmin, ContestForm, Meta, EntryAdmin, OfficialContestRelatedAdmin, Announcement, Contest, Meta (+26 more)

### Community 74 - "test-private.mjs"
Cohesion: 0.40
Nodes (4): host, items, player, room

### Community 75 - "services"
Cohesion: 0.12
Nodes (16): command, image, profiles, restart, volumes, image, volumes, services (+8 more)

### Community 76 - "Users.tsx"
Cohesion: 0.22
Nodes (12): Board, Member, MemberRow(), Metric, number(), Pager(), link(), points (+4 more)

### Community 78 - "devDependencies"
Cohesion: 0.14
Nodes (14): @tailwindcss/vite@^4.3.5, devDependencies, playwright-core@^1.66.1, @types/react@^19.2.0, @types/react-dom@^19.2.0, typescript@^6.0.0, vite@^8.0.0, @vitejs/plugin-react@^6.0.0 (+6 more)

### Community 79 - "PdfReader.tsx"
Cohesion: 0.08
Nodes (29): pdfjs-dist@^6.5.438, Attachment(), DocumentFile, DownloadFile(), Reader(), load(), Bookmark, Chapter (+21 more)

### Community 80 - "recipes.py"
Cohesion: 0.21
Nodes (8): build(), batch(), oracle(), build(), codeforces(), cses(), line(), brute()

### Community 82 - "Confirm.tsx"
Cohesion: 0.22
Nodes (13): ConfirmHost(), Request, AlertDialog(), AlertDialogAction(), AlertDialogCancel(), AlertDialogContent(), AlertDialogDescription(), AlertDialogFooter() (+5 more)

### Community 104 - "personalCompletions"
Cohesion: 0.24
Nodes (12): completionSource(), inLiteral(), insertSnippet(), personalCompletions(), acceptPending(), exact(), option(), source() (+4 more)

### Community 106 - "sortTimeline"
Cohesion: 0.90
Nodes (5): sortTimeline(), add(), less(), quick(), swap()

### Community 107 - "import_ai.py"
Cohesion: 0.14
Nodes (24): allowed_models(), automatic_notice(), catalog_panel(), check_model(), configure(), default_model(), locked_config(), locked_meter() (+16 more)

### Community 109 - "test-challenge.mjs"
Cohesion: 0.17
Nodes (9): account, beats, btn(), click(), errors, languages, presence, submits (+1 more)

### Community 110 - "test-visual-studio.mjs"
Cohesion: 0.25
Nodes (8): backend, click(), errors, loc(), root, run(), seek(), user

### Community 113 - "avatars.py"
Cohesion: 0.11
Nodes (7): avatar(), Avatar, get_user(), search_key(), users(), AvatarTests, crop()

### Community 116 - "cn"
Cohesion: 0.09
Nodes (27): Alert(), AlertDescription(), AlertTitle(), alertVariants, DropdownMenuCheckboxItem(), DropdownMenuContent(), DropdownMenuItem(), DropdownMenuLabel() (+19 more)

### Community 117 - "resources.py"
Cohesion: 0.10
Nodes (19): action_choices(), collection(), delete_record(), detail(), display(), field_schema(), filters(), form_data() (+11 more)

### Community 119 - "extraCompletion.ts"
Cohesion: 0.25
Nodes (8): @lezer/common@^1.5.7, builtins, Extra, extraOptions(), members, words(), Language, @lezer/common

### Community 120 - "learning/admin.py"
Cohesion: 0.25
Nodes (4): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin

### Community 121 - "imports.py"
Cohesion: 0.11
Nodes (35): authorize(), automate(), classify(), exhaustive(), generate(), identity(), output(), prepare() (+27 more)

### Community 123 - "next-themes"
Cohesion: 0.33
Nodes (5): next-themes@^0.4.6, sonner@^2.0.8, Toaster(), next-themes, sonner

### Community 125 - "polygon.py"
Cohesion: 0.25
Nodes (5): _body(), _pairs(), read_package(), package(), PolygonTests

### Community 126 - "kt_admin.py"
Cohesion: 0.22
Nodes (3): admin_name(), admin_results(), field_name()

### Community 128 - "test-navigation.mjs"
Cohesion: 0.40
Nodes (4): route(), failures, screens, snapshots

### Community 129 - "Profile.tsx"
Cohesion: 0.06
Nodes (43): User, Avatar(), AvatarDialog, AvatarEditor(), EditorProps, PhotoProps, Robot(), AvatarDialog() (+35 more)

### Community 130 - "model_catalog.py"
Cohesion: 0.39
Nodes (4): CatalogError, discover(), sync_pending(), text_models()

### Community 133 - "polygon.py"
Cohesion: 0.20
Nodes (10): _paragraphs(), _parts(), _rows(), text_preview(), can_share(), download(), info(), posts() (+2 more)

### Community 134 - "_extensions"
Cohesion: 0.43
Nodes (7): _extensions(), earn(), garden(), lis(), merge(), nearest(), values()

### Community 135 - "judge-2"
Cohesion: 0.12
Nodes (16): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+8 more)

### Community 140 - "SystemStatus.tsx"
Cohesion: 0.60
Nodes (3): checkHealth(), messages, SystemStatus()

### Community 145 - "import_worker.py"
Cohesion: 0.09
Nodes (27): authorize_entry(), active_languages(), Language, claim(), finish(), JudgeWorker, Run, Meta (+19 more)

### Community 146 - "ManagedAdmin"
Cohesion: 0.20
Nodes (5): CommentAdmin, ProposalAdmin, TopicAdmin, ManagedAdmin, TeamAdmin

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1032 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `Workspace.tsx`, `TraceScene.tsx`, `Contests.tsx`, `utils.ts`, `api`, `GlobalTools.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `Filters.tsx`, `Diagram.tsx`, `Catalog.tsx`, `ArrayStage.tsx`, `main.tsx`, `react`, `Visualize.tsx`, `Users.tsx`, `PdfReader.tsx`, `Confirm.tsx`, `cn`, `Profile.tsx`, `SystemStatus.tsx`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `verification.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14624505928853754 - nodes in this community are weakly interconnected._
- **Why does `playwright-core` connect `playwright-core` to `package.json`, `test-solve.mjs`, `test-virtual.mjs`, `test-session.mjs`, `test-first-use.mjs`, `test-learn.mjs`, `test-private.mjs`, `devDependencies`, `test-library.mjs`, `test-challenge.mjs`, `test-visual-studio.mjs`, `test-navigation.mjs`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Should `Workspace.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08846153846153847 - nodes in this community are weakly interconnected._
- **Why does `lucide-react` connect `react` to `Workspace.tsx`, `TraceScene.tsx`, `Contests.tsx`, `utils.ts`, `api`, `GlobalTools.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `Filters.tsx`, `Catalog.tsx`, `ArrayStage.tsx`, `main.tsx`, `react`, `Visualize.tsx`, `Users.tsx`, `PdfReader.tsx`, `cn`, `next-themes`, `Profile.tsx`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `TraceScene.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08385744234800839 - nodes in this community are weakly interconnected._