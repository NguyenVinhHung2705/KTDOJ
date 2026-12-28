# Graph Report - KTDOJ  (2026-12-28)

## Corpus Check
- 344 files · ~254,979 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 3238 nodes · 9033 edges · 144 communities (98 shown, 46 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 428 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `810fedc2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sources_http.py
- Manage.tsx
- TraceScene.tsx
- RankingTests
- Problem
- learning/urls.py
- test_rankings.py
- problems/catalog.py
- Contests.tsx
- react
- CMachine
- test_case_storage.py
- completion.ts
- api.py
- cases.py
- cn
- BrowserApiTests
- api
- django_db
- GlobalTools.tsx
- SolveLayout.tsx
- administration/admin.py
- Problem.tsx
- LearningTests
- package.json
- Machine
- Editor.tsx
- smoke
- Filters.tsx
- process
- fail
- sources.py
- scoring.py
- VectorRanges
- Parser
- test-solve.mjs
- accounts/admin.py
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
- json
- PresenceTests
- services
- ArrayStage.tsx
- PrivateContestTests
- test-session.mjs
- compilerOptions
- test-first-use.mjs
- environment
- main.tsx
- TraceError
- playwright-core
- Library.tsx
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
- Attempt
- test-library.mjs
- Confirm.tsx
- check_macro_solutions.py
- parse
- personalCompletions
- ktdoj
- CompareSort.tsx
- import_ai.py
- KnowledgeTests
- test-challenge.mjs
- test-visual-studio.mjs
- trace
- AvatarTests
- dropdown-menu.tsx
- resources.py
- AdminInterfaceTests
- extraCompletion.ts
- learning/admin.py
- imports.py
- CTraceTests
- next-themes
- ProblemAdmin
- layout
- smoke.py
- TraceStudio.tsx
- test-navigation.mjs
- Profile.tsx
- model_catalog.py
- freeze
- scripts
- polygon.py
- CTraceApiTests
- judge-2
- language.py
- StationAdmin
- TraceApiTests
- test_knowledge.py
- test-limits.sh
- import_worker.py
- ManagedAdmin

## God Nodes (most connected - your core abstractions)
1. `fail()` - 113 edges
2. `cn()` - 95 edges
3. `endpoint()` - 84 edges
4. `react` - 78 edges
5. `api()` - 70 edges
6. `Button()` - 62 edges
7. `Problem` - 60 edges
8. `lucide-react` - 54 edges
9. `Contest` - 51 edges
10. `useApi()` - 51 edges

## Surprising Connections (you probably didn't know these)
- `check()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/attempt.py
- `request()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/smoke.py → backend/judge_bridge/attempt.py
- `grade()` --calls--> `grading_seconds()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `valid_limits()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `checked_blob()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py

## Import Cycles
- 2-file cycle: `frontend/src/features/admin/RecordEditor.tsx -> frontend/src/features/admin/Workspace.tsx -> frontend/src/features/admin/RecordEditor.tsx`

## Communities (144 total, 46 thin omitted)

### Community 0 - "sources_http.py"
Cohesion: 0.16
Nodes (7): _body(), _policy(), _public_address(), read(), _request(), _unreserved(), NetworkTests

### Community 1 - "Manage.tsx"
Cohesion: 0.13
Nodes (18): AuditLog(), Dashboard(), Directory(), duration(), icons, Imports, Judge, Manage() (+10 more)

### Community 2 - "TraceScene.tsx"
Cohesion: 0.12
Nodes (36): Value, ArrayProps, Bits(), Board, Calls(), Cells(), CharacterGrid(), Euclid() (+28 more)

### Community 3 - "RankingTests"
Cohesion: 0.08
Nodes (7): DecisionForm, Meta, finalize_contest(), register_entry(), scoreboard(), ContestTests, RankingTests

### Community 4 - "Problem"
Cohesion: 0.09
Nodes (8): ImportAIConfig, Problem, ProblemRevision, Meta, Topic, RequestError, ReviewSocketTests, SubmissionPipeline

### Community 5 - "learning/urls.py"
Cohesion: 0.21
Nodes (14): Assessment, Meta, Plan, explanation(), ordered_topics(), plan_info(), proposal(), review_key() (+6 more)

### Community 6 - "test_rankings.py"
Cohesion: 0.08
Nodes (24): Comment, RatingBatch, RatingPolicy, _performances(), estimate(), field(), _posterior(), rating_name() (+16 more)

### Community 7 - "problems/catalog.py"
Cohesion: 0.05
Nodes (39): counting(), build(), batch(), oracle(), build(), codeforces(), cses(), line() (+31 more)

### Community 8 - "Contests.tsx"
Cohesion: 0.08
Nodes (48): dateTime(), useApi(), Badge(), badgeVariants, Back(), Badges(), Board, Cell (+40 more)

### Community 9 - "react"
Cohesion: 0.05
Nodes (67): checkHealth(), Button(), buttonVariants, Checkbox(), Input(), NativeSelect(), Switch(), Table() (+59 more)

### Community 10 - "CMachine"
Cohesion: 0.18
Nodes (3): CMachine, Flow, Frame

### Community 11 - "test_case_storage.py"
Cohesion: 0.15
Nodes (9): snapshot(), grading_seconds(), hidden(), package(), PolygonTests, RevisionTests, sample(), StorageMixin (+1 more)

### Community 12 - "completion.ts"
Cohesion: 0.10
Nodes (19): @codemirror/autocomplete@^6.20.4, bounds, collection, cppMembers, cppOptions, ordered, pyList, pyMembers (+11 more)

### Community 13 - "api.py"
Cohesion: 0.06
Nodes (9): avatar(), redirect_admin(), Limit, catalog(), create_trace(), demo(), field(), BrowserSession (+1 more)

### Community 14 - "cases.py"
Cohesion: 0.15
Nodes (15): _prepare(), problem_tests(), _store(), validate_problem_tests(), _validation_errors(), blob_path(), checked_blob(), digest() (+7 more)

### Community 15 - "cn"
Cohesion: 0.10
Nodes (24): Alert(), AlertDescription(), AlertTitle(), alertVariants, CommandSeparator(), CommandShortcut(), DialogFooter(), NativeSelectOptGroup() (+16 more)

### Community 17 - "api"
Cohesion: 0.04
Nodes (72): api(), go(), Account(), submit(), AuthPage(), submit(), Passwords(), Pending (+64 more)

### Community 18 - "django_db"
Cohesion: 0.05
Nodes (29): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+21 more)

### Community 19 - "GlobalTools.tsx"
Cohesion: 0.23
Nodes (17): fold(), Link, Results, SearchBox(), Command(), CommandDialog(), CommandGroup(), CommandInput() (+9 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.08
Nodes (34): ChallengeClock(), pause(), reset(), save(), start(), sync(), toggleMenu(), elapsedAt() (+26 more)

### Community 21 - "administration/admin.py"
Cohesion: 0.13
Nodes (7): AuditAdmin, AutoSourceAdmin, LogAdmin, ProblemRevisionAdmin, ReadOnly, RunAdmin, SubmissionAdmin

### Community 22 - "Problem.tsx"
Cohesion: 0.05
Nodes (80): ask(), act(), EditorSettings(), decode(), empty, Props, read(), SnippetDialog() (+72 more)

### Community 24 - "package.json"
Cohesion: 0.06
Nodes (46): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, cmdk@^1.1.1, @codemirror/lang-java@^6.0.3, @codemirror/lang-python@^6.2.1, @codemirror/lang-rust@^6.0.2, @codemirror/language@^6.13.1 (+38 more)

### Community 26 - "Editor.tsx"
Cohesion: 0.08
Nodes (21): @codemirror/commands@^6.11.2, @codemirror/lang-cpp@^6.0.3, @codemirror/state@^6.7.6, @codemirror/theme-one-dark@^6.1.3, configure(), defaults, DialogProps, loadMode (+13 more)

### Community 27 - "smoke"
Cohesion: 0.10
Nodes (19): bridge, fixtures, additional_contexts, context, dockerfile, name, services, smoke (+11 more)

### Community 28 - "Filters.tsx"
Cohesion: 0.18
Nodes (18): FilterPanel(), fold(), MobileFilters(), narrow, Panel, subscribe(), TopicPicker(), useNarrow() (+10 more)

### Community 29 - "process"
Cohesion: 0.07
Nodes (16): claim_page(), ServiceBusy, claim(), Command, process(), proposals(), reply(), AutomaticTests (+8 more)

### Community 30 - "fail"
Cohesion: 0.11
Nodes (35): control(), crawls(), recent(), require_admin(), scan(), selected_job(), choose(), case() (+27 more)

### Community 31 - "sources.py"
Cohesion: 0.11
Nodes (22): _editorials(), _blocks(), flush(), finish(), _icpc(), _limits(), _math(), parse_problem() (+14 more)

### Community 32 - "scoring.py"
Cohesion: 0.12
Nodes (24): csv_text(), export(), export_permissions(), result_file(), submission_file(), group_scores(), _historical_submissions(), individual_score() (+16 more)

### Community 34 - "Parser"
Cohesion: 0.36
Nodes (3): container_type(), Parser, decode()

### Community 35 - "test-solve.mjs"
Cohesion: 0.10
Nodes (12): assignment, btn(), click(), cm, errors, exam, historyScopes, input (+4 more)

### Community 36 - "accounts/admin.py"
Cohesion: 0.05
Nodes (11): AccountAdmin, AccountChangeForm, AccountCreationForm, AccountPasswordForm, GrantAdmin, _last_admin(), _revision(), SuperuserOnly (+3 more)

### Community 37 - "progress.py"
Cohesion: 0.19
Nodes (9): by_topic(), catalog(), positive(), validate_units(), Curriculum, Meta, digest(), Record (+1 more)

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.24
Nodes (14): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+6 more)

### Community 41 - "lessons.py"
Cohesion: 0.17
Nodes (10): Annotate, check(), example(), random_input(), simulate(), source(), spec_for(), run() (+2 more)

### Community 42 - "test-virtual.mjs"
Cohesion: 0.29
Nodes (7): at(), detail(), empty, practice, solved, tasks, user

### Community 43 - "fail"
Cohesion: 0.07
Nodes (39): encode_avatar(), Avatar, PendingRegistration, Profile, RegistrationWindow, clean_text(), contact_email(), fields() (+31 more)

### Community 44 - "judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 45 - "review-judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 46 - "Catalog.tsx"
Cohesion: 0.05
Nodes (60): PageProps, Modal(), Props, Catalog(), changeList(), save(), sortBy(), CatalogItem (+52 more)

### Community 47 - "Problem"
Cohesion: 0.10
Nodes (34): announce(), cancel(), open_room(), remove(), rotate(), register(), virtual(), Bookmark (+26 more)

### Community 48 - "json"
Cohesion: 0.13
Nodes (11): authenticate(), _read_exact(), receive_packet(), send_packet(), WireTests, main(), available(), check() (+3 more)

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
Nodes (23): announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start(), TooltipContent(), TooltipProvider() (+15 more)

### Community 58 - "TraceError"
Cohesion: 0.16
Nodes (10): Node, arguments(), extend_at(), lex(), flush(), Macros, significant(), stringify() (+2 more)

### Community 59 - "playwright-core"
Cohesion: 0.16
Nodes (9): errors, fixtures, raw, created, items, titles, user, verdicts (+1 more)

### Community 60 - "Library.tsx"
Cohesion: 0.13
Nodes (14): clean(), Cost(), Directory(), Entry, Growth(), Lesson(), Library(), Mark (+6 more)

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
Cohesion: 0.12
Nodes (16): ask(), current(), apply_proposal(), chat(), configured(), credentials(), decode_reply(), messages() (+8 more)

### Community 66 - "importer"
Cohesion: 0.12
Nodes (17): condition, depends_on, backend, judge-2, review-judge, command, depends_on, image (+9 more)

### Community 67 - "react"
Cohesion: 0.13
Nodes (28): extensionFor(), languageName(), advice, names, useResult(), count(), Feed, GradingProgress() (+20 more)

### Community 68 - "init.yml"
Cohesion: 0.22
Nodes (8): checker, output_limit_length, output_prefix_length, test_cases, in, out, points, wall_time_factor

### Community 69 - "Visualize.tsx"
Cohesion: 0.09
Nodes (27): Access, ArrayMemory(), Visit, cppSamples, cSamples, languages, pythonSamples, samples (+19 more)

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
Cohesion: 0.04
Nodes (34): Command, Command, Audit, AnnouncementAdmin, ContestAdmin, ContestForm, Meta, EntryAdmin (+26 more)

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
Cohesion: 0.09
Nodes (26): Attachment(), DocumentFile, DownloadFile(), Reader(), Bookmark, Chapter, chaptersFor(), walk() (+18 more)

### Community 80 - "Attempt"
Cohesion: 0.19
Nodes (7): Attempt, nonnegative(), TestResult, ProtocolError, AttemptTests, case(), event()

### Community 82 - "Confirm.tsx"
Cohesion: 0.22
Nodes (13): ConfirmHost(), Request, AlertDialog(), AlertDialogAction(), AlertDialogCancel(), AlertDialogContent(), AlertDialogDescription(), AlertDialogFooter() (+5 more)

### Community 83 - "check_macro_solutions.py"
Cohesion: 0.17
Nodes (4): compile_examples(), contest_source(), inputs(), verify()

### Community 84 - "parse"
Cohesion: 0.13
Nodes (5): fetch(), identify(), parse(), PilotTests, SourceTests

### Community 104 - "personalCompletions"
Cohesion: 0.43
Nodes (7): inLiteral(), insertSnippet(), personalCompletions(), acceptPending(), exact(), option(), source()

### Community 106 - "CompareSort.tsx"
Cohesion: 0.23
Nodes (12): CompareSort(), Race(), Sort, sorts, SortStep, sortTimeline(), add(), less() (+4 more)

### Community 107 - "import_ai.py"
Cohesion: 0.17
Nodes (23): allowed_models(), automatic_notice(), catalog_panel(), check_model(), configure(), default_model(), locked_config(), locked_meter() (+15 more)

### Community 109 - "test-challenge.mjs"
Cohesion: 0.17
Nodes (9): account, beats, btn(), click(), errors, languages, presence, submits (+1 more)

### Community 110 - "test-visual-studio.mjs"
Cohesion: 0.25
Nodes (8): backend, click(), errors, loc(), root, run(), seek(), user

### Community 116 - "dropdown-menu.tsx"
Cohesion: 0.14
Nodes (13): GlobalTools(), DropdownMenu(), DropdownMenuCheckboxItem(), DropdownMenuContent(), DropdownMenuItem(), DropdownMenuLabel(), DropdownMenuRadioGroup(), DropdownMenuRadioItem() (+5 more)

### Community 117 - "resources.py"
Cohesion: 0.10
Nodes (19): AccountsConfig, revoke_inactive_sessions(), action_choices(), collection(), delete_record(), detail(), display(), field_schema() (+11 more)

### Community 119 - "extraCompletion.ts"
Cohesion: 0.20
Nodes (11): @lezer/common@^1.5.7, completionSource(), visibleSymbols(), add(), text(), builtins, Extra, extraOptions() (+3 more)

### Community 120 - "learning/admin.py"
Cohesion: 0.25
Nodes (4): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin

### Community 121 - "imports.py"
Cohesion: 0.10
Nodes (37): edited(), program(), scoring(), authorize(), automate(), classify(), exhaustive(), generate() (+29 more)

### Community 123 - "next-themes"
Cohesion: 0.33
Nodes (5): next-themes@^0.4.6, sonner@^2.0.8, Toaster(), next-themes, sonner

### Community 126 - "smoke.py"
Cohesion: 0.46
Nodes (10): check(), finish(), grade(), handshake(), interrupt(), local_judge(), ping(), request() (+2 more)

### Community 127 - "TraceStudio.tsx"
Cohesion: 0.11
Nodes (10): Source(), Binding, nextQuestion(), Question, Props, TraceStudio(), predict(), Demo() (+2 more)

### Community 128 - "test-navigation.mjs"
Cohesion: 0.40
Nodes (4): route(), failures, screens, snapshots

### Community 129 - "Profile.tsx"
Cohesion: 0.06
Nodes (44): FormError, User, Avatar(), AvatarDialog, AvatarEditor(), EditorProps, PhotoProps, Robot() (+36 more)

### Community 130 - "model_catalog.py"
Cohesion: 0.43
Nodes (4): CatalogError, discover(), sync_pending(), text_models()

### Community 131 - "freeze"
Cohesion: 0.30
Nodes (3): freeze(), step(), LessonAPITests

### Community 132 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

### Community 133 - "polygon.py"
Cohesion: 0.18
Nodes (10): _paragraphs(), _parts(), _rows(), text_preview(), can_share(), download(), info(), posts() (+2 more)

### Community 135 - "judge-2"
Cohesion: 0.12
Nodes (16): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+8 more)

### Community 137 - "language.py"
Cohesion: 0.14
Nodes (10): Cursor, encoded_size(), Ref, same_target(), check_tokens(), is_numbers(), parse(), check_name() (+2 more)

### Community 145 - "import_worker.py"
Cohesion: 0.07
Nodes (30): overview(), active_languages(), score(), Language, claim(), Command, execute(), finish() (+22 more)

### Community 146 - "ManagedAdmin"
Cohesion: 0.13
Nodes (7): CommentAdmin, ProposalAdmin, TopicAdmin, ManagedAdmin, PolicyAdmin, RatingAdmin, TeamAdmin

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1029 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `Manage.tsx`, `TraceScene.tsx`, `Contests.tsx`, `cn`, `api`, `GlobalTools.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `Editor.tsx`, `Filters.tsx`, `Diagram.tsx`, `Catalog.tsx`, `ArrayStage.tsx`, `main.tsx`, `Library.tsx`, `react`, `Visualize.tsx`, `Users.tsx`, `PdfReader.tsx`, `Confirm.tsx`, `CompareSort.tsx`, `dropdown-menu.tsx`, `TraceStudio.tsx`, `Profile.tsx`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Manage.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._
- **Why does `playwright-core` connect `playwright-core` to `package.json`, `test-solve.mjs`, `test-virtual.mjs`, `test-session.mjs`, `test-first-use.mjs`, `test-learn.mjs`, `test-private.mjs`, `devDependencies`, `test-library.mjs`, `test-challenge.mjs`, `test-visual-studio.mjs`, `test-navigation.mjs`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `TraceScene.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11627906976744186 - nodes in this community are weakly interconnected._
- **Why does `fail()` connect `fail` to `RankingTests`, `Problem`, `learning/urls.py`, `api.py`, `scoring.py`, `fail`, `Problem`, `Contest`, `import_ai.py`, `resources.py`, `imports.py`, `polygon.py`, `import_worker.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `RankingTests` be split into smaller, more focused modules?**
  _Cohesion score 0.08405797101449275 - nodes in this community are weakly interconnected._