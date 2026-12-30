# Graph Report - KTDOJ  (2026-12-30)

## Corpus Check
- 345 files · ~255,644 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 28 file(s) not represented in the graph (top: (none) 16, .in 4, .out 4)

## Summary
- 3244 nodes · 9219 edges · 158 communities (107 shown, 51 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 424 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b704ba98`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Machine
- Manage.tsx
- Button
- RankingTests
- test_knowledge.py
- LearningTests
- test_rankings.py
- problems/catalog.py
- Contests.tsx
- api
- CMachine
- Problem
- completion.ts
- teams/views.py
- cases.py
- react
- BrowserApiTests
- Imports.tsx
- django_db
- GlobalTools.tsx
- SolveLayout.tsx
- register
- Problem.tsx
- interpreter.py
- package.json
- accounts/admin.py
- traceSamples.ts
- smoke
- Filters.tsx
- process
- endpoint
- sources_http.py
- scoring.py
- problems/views.py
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
- TraceError
- Attempt
- PresenceTests
- services
- ArrayStage.tsx
- PrivateContestTests
- test-session.mjs
- compilerOptions
- test-first-use.mjs
- environment
- main.tsx
- worker.py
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
- useApi
- components.json
- test-learn.mjs
- backend
- django_db
- test-private.mjs
- services
- Users.tsx
- HealthTests
- devDependencies
- PdfReader.tsx
- recipes.py
- test-library.mjs
- Confirm.tsx
- Editor.tsx
- sources_icpc.py
- personalCompletions
- ktdoj
- sortTimeline
- import_ai.py
- KnowledgeTests
- test-challenge.mjs
- test-visual-studio.mjs
- Snippets.tsx
- AvatarTests
- cn
- resources.py
- AdminInterfaceTests
- learning/urls.py
- learning/admin.py
- imports.py
- CTraceTests
- json
- ProblemAdmin
- sources_html.py
- parse
- Props
- test-navigation.mjs
- Modal
- test_automatic.py
- freeze
- ContestAdmin
- polygon.py
- _extensions
- judge-2
- sources.py
- send_packet
- TraceApiTests
- SystemStatus.tsx
- VectorRanges
- test-limits.sh
- AvatarDialog
- import_worker.py
- ManagedAdmin
- Props
- Progress
- useDraft
- seed_catalog
- SnippetDialog
- queue_again
- grading_slot
- Command
- scripts
- Props

## God Nodes (most connected - your core abstractions)
1. `fail()` - 113 edges
2. `cn()` - 97 edges
3. `endpoint()` - 84 edges
4. `react` - 79 edges
5. `api()` - 70 edges
6. `Button()` - 62 edges
7. `Problem` - 60 edges
8. `lucide-react` - 54 edges
9. `Pending()` - 51 edges
10. `Contest` - 51 edges

## Surprising Connections (you probably didn't know these)
- `check()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/attempt.py
- `request()` --uses--> `Attempt`  [INFERRED]
  infrastructure/judge/smoke.py → backend/judge_bridge/attempt.py
- `dispatch()` --calls--> `valid_limits()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `dispatch()` --calls--> `checked_blob()`  [INFERRED]
  infrastructure/judge/worker.py → backend/judge_bridge/cases.py
- `check()` --calls--> `digest()`  [INFERRED]
  infrastructure/judge/language_checks.py → backend/judge_bridge/cases.py

## Import Cycles
- 2-file cycle: `frontend/src/features/admin/RecordEditor.tsx -> frontend/src/features/admin/Workspace.tsx -> frontend/src/features/admin/RecordEditor.tsx`

## Communities (158 total, 51 thin omitted)

### Community 1 - "Manage.tsx"
Cohesion: 0.14
Nodes (18): AuditLog(), Dashboard(), Directory(), duration(), icons, Imports, Item, Judge (+10 more)

### Community 2 - "Button"
Cohesion: 0.04
Nodes (89): Button(), buttonVariants, NativeSelect(), Slider(), Access, ArrayMemory(), Props, Value (+81 more)

### Community 3 - "RankingTests"
Cohesion: 0.09
Nodes (7): DecisionForm, Meta, finalize_contest(), register_entry(), scoreboard(), ContestTests, RankingTests

### Community 6 - "test_rankings.py"
Cohesion: 0.10
Nodes (19): Avatar, _performances(), estimate(), field(), _posterior(), rating_name(), _root(), history() (+11 more)

### Community 7 - "problems/catalog.py"
Cohesion: 0.16
Nodes (17): _array(), _balanced(), _basics(), _beacon(), _bus(), Exercise, _frames(), _labels() (+9 more)

### Community 8 - "Contests.tsx"
Cohesion: 0.10
Nodes (32): Back(), Badges(), Board, Cell, Clock(), tick(), clockText(), ContestDetail() (+24 more)

### Community 9 - "api"
Cohesion: 0.08
Nodes (45): api(), go(), ask(), submit(), apply(), TeamPanel(), act(), ImportAISettings() (+37 more)

### Community 11 - "Problem"
Cohesion: 0.12
Nodes (12): Problem, ProblemRevision, Meta, snapshot(), grading_seconds(), hidden(), package(), PolygonTests (+4 more)

### Community 12 - "completion.ts"
Cohesion: 0.07
Nodes (30): @codemirror/autocomplete@^6.20.4, @lezer/common@^1.5.7, bounds, collection, cppMembers, cppOptions, ordered, pyList (+22 more)

### Community 13 - "teams/views.py"
Cohesion: 0.17
Nodes (8): locked_team(), synchronize_roster(), validate_roster(), audit(), person(), team_name(), teams(), update_team()

### Community 14 - "cases.py"
Cohesion: 0.13
Nodes (17): _prepare(), prepare_tests(), problem_tests(), read_case(), _store(), validate_problem_tests(), _validation_errors(), blob_path() (+9 more)

### Community 15 - "react"
Cohesion: 0.08
Nodes (25): SliderProps, Table(), TableBody(), TableCell(), TableHead(), TableHeader(), TableRow(), TooltipContent() (+17 more)

### Community 16 - "BrowserApiTests"
Cohesion: 0.11
Nodes (3): ProblemPresence, Meta, BrowserApiTests

### Community 17 - "Imports.tsx"
Cohesion: 0.06
Nodes (53): Checkbox(), Input(), Tabs(), TabsContent(), TabsList(), tabsListVariants, TabsTrigger(), Textarea() (+45 more)

### Community 18 - "django_db"
Cohesion: 0.08
Nodes (15): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+7 more)

### Community 19 - "GlobalTools.tsx"
Cohesion: 0.15
Nodes (22): fold(), GlobalTools(), Link, Results, SearchBox(), ThemeSwitch(), Command(), CommandDialog() (+14 more)

### Community 20 - "SolveLayout.tsx"
Cohesion: 0.08
Nodes (33): ChallengeClock(), pause(), reset(), save(), start(), sync(), toggleMenu(), elapsedAt() (+25 more)

### Community 21 - "register"
Cohesion: 0.15
Nodes (7): AuditAdmin, AutoSourceAdmin, LogAdmin, ProblemRevisionAdmin, ReadOnly, RunAdmin, StationAdmin

### Community 22 - "Problem.tsx"
Cohesion: 0.06
Nodes (53): Badge(), badgeVariants, EditorSettings(), Attempt, Batch, Code, matches(), normalize() (+45 more)

### Community 23 - "interpreter.py"
Cohesion: 0.12
Nodes (12): Cursor, encoded_size(), Flow, Ref, same_target(), check_tokens(), is_call(), is_numbers() (+4 more)

### Community 24 - "package.json"
Cohesion: 0.05
Nodes (55): dependencies, class-variance-authority@^0.7.1, clsx@^2.1.1, cmdk@^1.1.1, @codemirror/commands@^6.11.2, @codemirror/lang-java@^6.0.3, @codemirror/lang-rust@^6.0.2, @codemirror/language@^6.13.1 (+47 more)

### Community 25 - "accounts/admin.py"
Cohesion: 0.14
Nodes (5): AccountChangeForm, AccountCreationForm, AccountPasswordForm, _last_admin(), _revision()

### Community 26 - "traceSamples.ts"
Cohesion: 0.20
Nodes (9): @codemirror/lang-cpp@^6.0.3, @codemirror/lang-python@^6.2.1, cppSamples, cSamples, languages, pythonSamples, samples, @codemirror/lang-cpp (+1 more)

### Community 27 - "smoke"
Cohesion: 0.10
Nodes (19): bridge, fixtures, additional_contexts, context, dockerfile, name, services, smoke (+11 more)

### Community 28 - "Filters.tsx"
Cohesion: 0.15
Nodes (22): FilterPanel(), fold(), MobileFilters(), narrow, Panel, subscribe(), TopicPicker(), useNarrow() (+14 more)

### Community 29 - "process"
Cohesion: 0.08
Nodes (15): claim_page(), claim(), Command, process(), proposals(), reply(), AutomaticTests, repaired() (+7 more)

### Community 30 - "endpoint"
Cohesion: 0.08
Nodes (38): logout(), case(), detail(), details(), edit(), get_item(), log(), summary() (+30 more)

### Community 31 - "sources_http.py"
Cohesion: 0.15
Nodes (7): _body(), _policy(), _public_address(), read(), _request(), _unreserved(), NetworkTests

### Community 32 - "scoring.py"
Cohesion: 0.10
Nodes (27): export_permissions(), config(), controls(), create(), edit(), invite_url(), mine(), owned() (+19 more)

### Community 33 - "problems/views.py"
Cohesion: 0.07
Nodes (21): SubmissionAdmin, authorize_entry(), Comment, Bookmark, Meta, Collection, Meta, Proposal (+13 more)

### Community 34 - "Parser"
Cohesion: 0.36
Nodes (3): container_type(), Parser, decode()

### Community 35 - "test-solve.mjs"
Cohesion: 0.10
Nodes (12): assignment, btn(), click(), cm, errors, exam, historyScopes, input (+4 more)

### Community 36 - "AccountAdmin"
Cohesion: 0.13
Nodes (3): AccountAdmin, GrantAdmin, SuperuserOnly

### Community 37 - "progress.py"
Cohesion: 0.25
Nodes (7): by_topic(), catalog(), positive(), validate_units(), Curriculum, Meta, seed_learning()

### Community 38 - "pack_first.py"
Cohesion: 0.06
Nodes (12): add(), scalar(), _add(), _any_array(), _array(), _bound(), _fold(), _pattern() (+4 more)

### Community 40 - "Diagram.tsx"
Cohesion: 0.24
Nodes (14): Cells(), Diagram(), Edge, Geometry(), path(), pos(), matrix(), Network() (+6 more)

### Community 41 - "lessons.py"
Cohesion: 0.12
Nodes (19): Annotate, check(), example(), freeze(), Limit, random_input(), simulate(), step() (+11 more)

### Community 42 - "test-virtual.mjs"
Cohesion: 0.29
Nodes (7): at(), detail(), empty, practice, solved, tasks, user

### Community 43 - "fail"
Cohesion: 0.08
Nodes (42): encode_avatar(), PendingRegistration, Profile, RegistrationWindow, clean_text(), contact_email(), fields(), identity_available() (+34 more)

### Community 44 - "judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 45 - "review-judge"
Cohesion: 0.14
Nodes (14): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+6 more)

### Community 46 - "Catalog.tsx"
Cohesion: 0.07
Nodes (38): Catalog(), changeList(), save(), sortBy(), CatalogItem, columns, Explore(), Item (+30 more)

### Community 47 - "TraceError"
Cohesion: 0.16
Nodes (10): Node, arguments(), extend_at(), lex(), flush(), Macros, significant(), stringify() (+2 more)

### Community 48 - "Attempt"
Cohesion: 0.20
Nodes (7): Attempt, nonnegative(), TestResult, ProtocolError, AttemptTests, case(), event()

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
Cohesion: 0.04
Nodes (62): FormError, User, announce(), previousOwner(), useBrowserSession(), leave(), pulse(), start() (+54 more)

### Community 58 - "worker.py"
Cohesion: 0.19
Nodes (7): authenticate(), main(), available(), check(), dispatch(), grade(), main()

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
Cohesion: 0.11
Nodes (19): ask(), edited(), program(), choose(), current(), apply_proposal(), chat(), configured() (+11 more)

### Community 66 - "importer"
Cohesion: 0.12
Nodes (17): condition, depends_on, backend, judge-2, review-judge, command, depends_on, image (+9 more)

### Community 67 - "react"
Cohesion: 0.12
Nodes (27): PageProps, extensionFor(), languageName(), useResult(), count(), Feed, GradingProgress(), Item (+19 more)

### Community 68 - "init.yml"
Cohesion: 0.22
Nodes (8): checker, output_limit_length, output_prefix_length, test_cases, in, out, points, wall_time_factor

### Community 69 - "useApi"
Cohesion: 0.06
Nodes (49): dateTime(), useApi(), Progress(), Skeleton(), Post, PostContent(), PostDetails(), Action (+41 more)

### Community 70 - "components.json"
Cohesion: 0.11
Nodes (17): aliases, components, hooks, lib, ui, utils, iconLibrary, rsc (+9 more)

### Community 71 - "test-learn.mjs"
Cohesion: 0.14
Nodes (8): actions, assessment, course, errors, gcd, last, sum, units

### Community 72 - "backend"
Cohesion: 0.29
Nodes (7): command, depends_on, image, volumes, condition, db, backend

### Community 73 - "django_db"
Cohesion: 0.04
Nodes (31): Migration, Migration, Migration, Migration, Migration, ContestForm, Meta, Migration (+23 more)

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
Cohesion: 0.10
Nodes (21): Attachment(), DocumentFile, DownloadFile(), Reader(), chaptersFor(), walk(), Contents(), currentChapter() (+13 more)

### Community 80 - "recipes.py"
Cohesion: 0.21
Nodes (8): build(), batch(), oracle(), build(), codeforces(), cses(), line(), brute()

### Community 82 - "Confirm.tsx"
Cohesion: 0.24
Nodes (12): ConfirmHost(), Request, AlertDialog(), AlertDialogAction(), AlertDialogCancel(), AlertDialogContent(), AlertDialogDescription(), AlertDialogFooter() (+4 more)

### Community 83 - "Editor.tsx"
Cohesion: 0.11
Nodes (14): configure(), defaults, DialogProps, loadMode, modes, Preferences, Props, read() (+6 more)

### Community 84 - "sources_icpc.py"
Cohesion: 0.18
Nodes (4): fetch(), add_judge_data(), _pairs(), PilotTests

### Community 104 - "personalCompletions"
Cohesion: 0.43
Nodes (7): inLiteral(), insertSnippet(), personalCompletions(), acceptPending(), exact(), option(), source()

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

### Community 112 - "Snippets.tsx"
Cohesion: 0.15
Nodes (16): decode(), empty, Props, read(), Snippet, useSnippets(), save(), sync() (+8 more)

### Community 116 - "cn"
Cohesion: 0.09
Nodes (24): Alert(), AlertDescription(), AlertTitle(), alertVariants, AlertDialogMedia(), CommandSeparator(), CommandShortcut(), DropdownMenuLabel() (+16 more)

### Community 117 - "resources.py"
Cohesion: 0.06
Nodes (25): AccountsConfig, revoke_inactive_sessions(), avatar(), action_choices(), collection(), delete_record(), detail(), display() (+17 more)

### Community 119 - "learning/urls.py"
Cohesion: 0.25
Nodes (13): Assessment, Meta, Plan, explanation(), ordered_topics(), plan_info(), proposal(), review_key() (+5 more)

### Community 120 - "learning/admin.py"
Cohesion: 0.25
Nodes (4): AssessmentAdmin, CurriculumAdmin, HistoryAdmin, PlanAdmin

### Community 121 - "imports.py"
Cohesion: 0.12
Nodes (34): scoring(), authorize(), automate(), classify(), exhaustive(), generate(), identity(), output() (+26 more)

### Community 122 - "CTraceTests"
Cohesion: 0.06
Nodes (5): trace(), CTraceApiTests, CTraceTests, line_of(), TraceTests

### Community 123 - "json"
Cohesion: 0.17
Nodes (3): _read_exact(), receive_packet(), WireTests

### Community 125 - "sources_html.py"
Cohesion: 0.22
Nodes (12): _blocks(), flush(), _icpc(), _limits(), _math(), parse_problem(), _pre(), _prepare() (+4 more)

### Community 126 - "parse"
Cohesion: 0.21
Nodes (3): identify(), parse(), SourceTests

### Community 128 - "test-navigation.mjs"
Cohesion: 0.40
Nodes (4): route(), failures, screens, snapshots

### Community 129 - "Modal"
Cohesion: 0.20
Nodes (12): Modal(), Props, ProfileData, Achievements(), Badge, Distribution(), Emblem(), milestones() (+4 more)

### Community 130 - "test_automatic.py"
Cohesion: 0.14
Nodes (21): control(), crawls(), recent(), require_admin(), scan(), selected_job(), enqueue(), workspace() (+13 more)

### Community 132 - "ContestAdmin"
Cohesion: 0.12
Nodes (5): AnnouncementAdmin, ContestAdmin, EntryAdmin, OfficialContestRelatedAdmin, PreserveHistoryAdmin

### Community 133 - "polygon.py"
Cohesion: 0.15
Nodes (13): _body(), _pairs(), read_package(), _paragraphs(), _parts(), _rows(), text_preview(), can_share() (+5 more)

### Community 134 - "_extensions"
Cohesion: 0.43
Nodes (7): _extensions(), earn(), garden(), lis(), merge(), nearest(), values()

### Community 135 - "judge-2"
Cohesion: 0.12
Nodes (16): cap_drop, cpus, image, init, mem_limit, memswap_limit, network_mode, pids_limit (+8 more)

### Community 137 - "sources.py"
Cohesion: 0.22
Nodes (8): _editorials(), finish(), sample(), soup_for(), _library_checker(), _links(), _text(), vnoj_page()

### Community 138 - "send_packet"
Cohesion: 0.45
Nodes (11): send_packet(), check(), finish(), grade(), handshake(), interrupt(), local_judge(), ping() (+3 more)

### Community 140 - "SystemStatus.tsx"
Cohesion: 0.60
Nodes (3): checkHealth(), messages, SystemStatus()

### Community 143 - "AvatarDialog"
Cohesion: 0.29
Nodes (9): AvatarDialog(), choose(), move(), nudge(), pan(), save(), centered(), readImage() (+1 more)

### Community 145 - "import_worker.py"
Cohesion: 0.06
Nodes (22): Topic, scaled_points(), score(), Language, claim(), Command, execute(), finish() (+14 more)

### Community 146 - "ManagedAdmin"
Cohesion: 0.13
Nodes (7): CommentAdmin, ProposalAdmin, TopicAdmin, ManagedAdmin, PolicyAdmin, RatingAdmin, TeamAdmin

### Community 149 - "Progress"
Cohesion: 0.31
Nodes (3): digest(), Progress, Record

### Community 150 - "useDraft"
Cohesion: 0.47
Nodes (9): editorLanguage(), load(), read(), useDraft(), change(), remember(), save(), update() (+1 more)

### Community 152 - "SnippetDialog"
Cohesion: 0.53
Nodes (5): SnippetDialog(), canLeave(), choose(), edit(), remove()

### Community 156 - "scripts"
Cohesion: 0.50
Nodes (4): scripts, build, dev, preview

## Knowledge Gaps
- **1 isolated node(s):** `ktdoj`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1027 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `react` to `Manage.tsx`, `Button`, `Contests.tsx`, `api`, `Imports.tsx`, `GlobalTools.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `Filters.tsx`, `Diagram.tsx`, `Catalog.tsx`, `ArrayStage.tsx`, `main.tsx`, `react`, `useApi`, `Users.tsx`, `PdfReader.tsx`, `Confirm.tsx`, `Editor.tsx`, `Snippets.tsx`, `cn`, `Modal`, `SystemStatus.tsx`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **What connects `ktdoj` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Manage.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Why does `playwright-core` connect `playwright-core` to `package.json`, `test-solve.mjs`, `test-virtual.mjs`, `test-session.mjs`, `test-first-use.mjs`, `test-learn.mjs`, `test-private.mjs`, `devDependencies`, `test-library.mjs`, `test-challenge.mjs`, `test-visual-studio.mjs`, `test-navigation.mjs`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Should `Button` be split into smaller, more focused modules?**
  _Cohesion score 0.03966942148760331 - nodes in this community are weakly interconnected._
- **Why does `lucide-react` connect `Button` to `Manage.tsx`, `Contests.tsx`, `api`, `react`, `Imports.tsx`, `GlobalTools.tsx`, `SolveLayout.tsx`, `Problem.tsx`, `package.json`, `Filters.tsx`, `Catalog.tsx`, `ArrayStage.tsx`, `main.tsx`, `react`, `useApi`, `Users.tsx`, `PdfReader.tsx`, `Editor.tsx`, `Snippets.tsx`, `cn`, `Modal`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `RankingTests` be split into smaller, more focused modules?**
  _Cohesion score 0.09045680687471733 - nodes in this community are weakly interconnected._