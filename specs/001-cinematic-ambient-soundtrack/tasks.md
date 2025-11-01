# Tasks: Man of Steel風シネマティック・アンビエント音源システム

**Input**: Design documents from `/specs/001-cinematic-ambient-soundtrack/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: このプロジェクトでは統合テストとパフォーマンステストを実施します。ユニットテストはPython CLIの設定バリデーション部分に限定します。

**Organization**: タスクはユーザーストーリー別に分類され、各ストーリーを独立して実装・テスト可能にします。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 並列実行可能（異なるファイル、依存関係なし）
- **[Story]**: タスクが属するユーザーストーリー（US1, US2, US3）
- 記述には正確なファイルパスを含める

## Path Conventions

このプロジェクトは**Single project**タイプです：
- Pythonソース: `src/cli/`
- Haskellソース: `src/tidal/`
- SuperColliderソース: `src/supercollider/`
- テスト: `tests/unit/`, `tests/integration/`
- 設定スキーマ: `src/lib/schemas/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: プロジェクト初期化と基本構造の構築

- [X] T001 Create project directory structure (src/cli, src/tidal, src/supercollider, src/lib/schemas, tests/unit, tests/integration, tests/fixtures, docs)
- [X] T002 Initialize Python project with setup.py and requirements.txt (dependencies: click>=8.1.0, python-osc>=1.8.0, schedule>=1.2.0, jsonschema>=4.20.0, psutil>=5.9.0)
- [X] T003 [P] Create .gitignore for Python, Haskell, SuperCollider (*.pyc, __pycache__/, dist/, build/, *.hi, *.o, ~.config/man-of-steel-soundtrack/)
- [X] T004 [P] Create README.md with project overview and quickstart reference
- [X] T005 [P] Copy JSON Schema to src/lib/schemas/config-schema.json from contracts/config-schema.json

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 全ユーザーストーリーに必要なコアインフラストラクチャ

**⚠️ CRITICAL**: このフェーズが完了するまで、いかなるユーザーストーリーも開始できません

- [X] T006 Implement JSON config loader with validation in src/cli/config.py (read config.json, validate against JSON Schema, fallback to defaults on error)
- [X] T007 [P] Create UserConfig class with default values in src/cli/config.py (drumProbability=20, reverbTime=8, volume=-14, buildSpeed=30, orchestraEnabled=False)
- [X] T008 [P] Implement CLI base structure with click in src/cli/soundtrack.py (main group, --version, --verbose, --config options)
- [X] T009 [P] Create logging utility in src/cli/utils.py (structured logging to stdout/stderr with [INFO], [WARNING], [ERROR] prefixes)
- [X] T010 [P] Implement PID file management in src/cli/utils.py (create/read/delete ~/.config/man-of-steel-soundtrack/soundtrack.pid)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - 集中作業セッションの開始と2時間連続再生 (Priority: P1) 🎯 MVP

**Goal**: ユーザーがターミナルコマンドで2時間の連続音源を起動し、低域推進力と巨大ホール残響を持つMan of Steel風アンビエントを再生できる

**Independent Test**: `soundtrack start` を実行し、2時間の連続再生が中断なく行われることを確認。音響的に低域ドラム（40-80Hz）と長い残響（T60=6-10秒）が感じられることを確認。

### Implementation for User Story 1

#### CLI Commands

- [X] T011 [P] [US1] Implement `soundtrack init` command in src/cli/soundtrack.py (create ~/.config/man-of-steel-soundtrack/, write default config.json, write default phases.json)
- [X] T012 [P] [US1] Implement `soundtrack validate-config` command in src/cli/soundtrack.py (load config, validate with JSON Schema, display errors/warnings with line numbers)
- [X] T013 [US1] Implement `soundtrack start` command in src/cli/soundtrack.py (load config, validate, check PID, start SuperCollider/TidalCycles processes, create PID file, wait for Ctrl+C)
- [X] T014 [US1] Implement `soundtrack stop` command in src/cli/soundtrack.py (read PID, send SIGTERM to processes, wait for graceful shutdown, delete PID file, handle --force with SIGKILL)
- [X] T015 [US1] Implement `soundtrack status` command in src/cli/soundtrack.py (read PID, check process status, display uptime, current phase, CPU/memory usage with psutil, support --format json and --watch modes)

#### SuperCollider SynthDefs

- [X] T016 [P] [US1] Create SuperCollider startup script in src/supercollider/startup.scd (boot server, configure audio device, set buffer size to 512, sample rate to 48000)
- [X] T017 [P] [US1] Implement bass drum SynthDef in src/supercollider/synthdefs.scd (frequency 40-80Hz, attack 0.01s, decay 0.5s, sustain 0, release 0.3s, with detailed Japanese comments explaining each parameter)
- [X] T018 [P] [US1] Implement JPverb hall reverb SynthDef in src/supercollider/synthdefs.scd (T60 6-10 seconds, size >= 0.9, predelay 0.02s, lowpass cutoff 200Hz with BLowPass, with landscape imagery comments like "大聖堂の中で音が響くような壮大な空間感")
- [X] T019 [US1] Implement OSC message handlers in src/supercollider/osc_handlers.scd (listen on port 57120, handle /density, /reverbTime, /volume messages from Python scheduler)

#### TidalCycles Patterns

- [X] T020 [P] [US1] Create TidalCycles boot script in src/tidal/Boot.hs (import Sound.Tidal.Context, connect to SuperCollider on port 57120, configure cps)
- [X] T021 [US1] Implement base drum pattern in src/tidal/Patterns.hs (4/4 time signature, 8th note basis, degradeBy for 20% probability, room 0.8 for reverb send, with detailed Japanese comments including landscape imagery)
- [X] T022 [US1] Implement polyrhythm helper functions in src/tidal/Polymeter.hs (3:2 and 5:4 polymeter generators with 10-20% probability, detailed comments explaining rhythmic effect)
- [X] T023 [US1] Implement config reader in src/tidal/Config.hs (parse ~/.config/man-of-steel-soundtrack/config.json using aeson, pass drumProbability to pattern)

#### Build Phase Scheduler

- [X] T024 [US1] Create BuildPhase class in src/cli/scheduler.py (startTime, endTime, densityParameter, orchestraEnabled, description fields)
- [X] T025 [US1] Implement phase scheduler with python-schedule in src/cli/scheduler.py (load phases.json, schedule OSC messages to SuperCollider at phase transitions every buildSpeed minutes, send /density messages)
- [X] T026 [US1] Generate default phases.json in src/cli/scheduler.py (Phase 1: 0-30min density=0.15 "静かな導入部", Phase 2: 30-60min density=0.25 "緩やかな高揚", Phase 3: 60-120min density=0.20 "安定した持続")
- [X] T027 [US1] Implement auto-loop logic in src/cli/scheduler.py (after 2 hours / 7200 seconds, reset phase to Phase 1, restart scheduler, ensure seamless transition)

#### Monitoring & Performance

- [X] T028 [P] [US1] Implement CPU/memory monitor in src/cli/monitor.py (use psutil to measure CPU % and memory MB, log warning if CPU > 20% or memory > 600MB)
- [X] T029 [US1] Add performance logging to `soundtrack start` (log CPU/memory every 10 minutes during playback)

#### Documentation & Comments

- [X] T030 [P] [US1] Add detailed landscape imagery comments to all Python code (each parameter with sonic effect description like "確率20% = 5秒に1回程度ドラムが鳴る（静かな夜の森に時折響く遠雷）")
- [X] T031 [P] [US1] Add detailed landscape imagery comments to all Haskell code (pattern parameters with musical effect descriptions)
- [X] T032 [P] [US1] Add detailed landscape imagery comments to all SuperCollider code (synth parameters with spatial effect descriptions like "残響時間8秒 = 大聖堂の中で音が響くような壮大な空間感")

**Checkpoint**: User Story 1 should be fully functional - `soundtrack start` plays 2-hour cinematic ambient with auto-loop

---

## Phase 4: User Story 2 - 音響パラメータのカスタマイズ (Priority: P2)

**Goal**: ユーザーがJSON設定ファイルを編集し、ドラム確率・残響時間・音量・ビルド速度をカスタマイズできる

**Independent Test**: config.jsonを編集（例：drumProbability=10, reverbTime=10）し、`soundtrack start`で変更が反映されることを確認。音響的に疎密の変化と残響の深さが調整されることを検証。

### Implementation for User Story 2

#### Config Validation Enhancement

- [x] T033 [P] [US2] Enhance JSON Schema validation in src/cli/config.py (add range warnings like "drumProbability > 30% may disturb concentration", "reverbTime < 6 seconds reduces spatial effect")
- [x] T034 [US2] Implement config validation with warnings in `soundtrack validate-config` (display warnings in yellow, errors in red, suggest recommended ranges)
- [x] T035 [US2] Add --strict flag to `soundtrack validate-config` (treat warnings as errors, exit code 2 if warnings present)

#### Dynamic Config Reload

- [ ] T036 [US2] Implement config hot-reload logic in src/cli/scheduler.py (detect config.json changes via file modification time, reload and send updated OSC messages to SuperCollider/TidalCycles without full restart - OPTIONAL for V1, may require restart instead)
- [ ] T037 [US2] Update TidalCycles Config.hs to support dynamic parameter updates (expose OSC handler for drumProbability changes)
- [ ] T038 [US2] Update SuperCollider osc_handlers.scd to support dynamic reverbTime and volume changes (implement parameter interpolation to avoid sudden jumps)

#### Advanced Settings (Optional)

- [x] T039 [P] [US2] Add "advanced" section support in config.py (polymeterProbability, lowpassCutoff, bufferSize, sampleRate with validation)
- [ ] T040 [US2] Wire advanced.bufferSize to SuperCollider startup (update src/supercollider/startup.scd to read buffer size from config via environment variable or file)

#### User Guidance

- [x] T041 [P] [US2] Create example config files in tests/fixtures/ (minimal_config.json with drumProbability=10 for quiet, dynamic_config.json with drumProbability=30 for energetic)
- [x] T042 [P] [US2] Add config template comments in default config.json (include landscape imagery explanations for each parameter inline)

**Checkpoint**: User Story 2 complete - users can customize all audio parameters via JSON and see immediate effect on playback

---

## Phase 5: User Story 3 - オーケストラレイヤーの追加による壮大さの拡張 (Priority: P3)

**Goal**: 上級ユーザーが外部オーケストラ音源（VST/AU）を統合し、弦・金管のサステインレイヤーを追加できる

**Independent Test**: オーケストラ音源（例：Spitfire Audio BBC SO）をインストールし、config.jsonで`orchestraEnabled: true`を設定。起動後に弦のサステイン（C-G-D）が-18dB以下で重なることを確認。

### Implementation for User Story 3

#### MIDI Output Configuration

- [x] T043 [P] [US3] Extend config schema with orchestra fields in src/lib/schemas/config-schema.json (orchestraMidiPort string, orchestraVolume number min=-60 max=-6 default=-18)
- [x] T044 [US3] Implement MIDI port enumeration in src/cli/utils.py (use python-rtmidi to list available MIDI ports on macOS, display in error message if orchestraMidiPort not found)
- [x] T045 [US3] Add orchestraEnabled check to `soundtrack start` (if True but orchestraMidiPort invalid, display warning and proceed without orchestra layer)

#### TidalCycles MIDI Integration

- [x] T046 [US3] Create MIDI stream initialization in src/tidal/Boot.hs (use midiStream to connect to orchestraMidiPort from config, handle connection failure gracefully)
- [x] T047 [P] [US3] Implement strings sustain pattern in src/tidal/Patterns.hs (MIDI notes C3-G3-D4 for open 5th, whole notes, velocity 40-60 for pp-mp, send to orchestra MIDI stream)
- [x] T048 [P] [US3] Implement brass sostenuto pattern in src/tidal/Patterns.hs (MIDI notes for brass section, triggered after 40 minutes / phase 2, gradual crescendo from pp to mp)

#### Build Phase Orchestra Control

- [x] T049 [US3] Update BuildPhase class to include orchestraEnabled flag in src/cli/scheduler.py
- [x] T050 [US3] Update phase scheduler to send /orchestra OSC messages in src/cli/scheduler.py (send 1 when orchestraEnabled=true in phase, 0 otherwise)
- [x] T051 [US3] Implement /orchestra handler in src/supercollider/osc_handlers.scd (mute/unmute orchestra MIDI output, apply -18dB attenuation)

#### Graceful Degradation

- [x] T052 [US3] Add orchestra layer to graceful degradation logic in src/cli/scheduler.py (on error, disable orchestra first before disabling reverb, send /orchestra 0 message)
- [x] T053 [US3] Update error notification in `soundtrack start` (if orchestra fails, display "Orchestra layer disabled, continuing with basic audio")

#### Documentation

- [x] T054 [P] [US3] Create orchestra setup guide in docs/ORCHESTRA_SETUP.md (step-by-step for Spitfire Audio BBC SO, Carla VST host, IAC Driver MIDI bus on macOS)
- [x] T055 [P] [US3] Add orchestra troubleshooting section in docs/TROUBLESHOOTING.md (common issues: MIDI port not found, VST not loading, audio dropouts with orchestra)

**Checkpoint**: User Story 3 complete - advanced users can add orchestral layers for richer soundscape

---

## Phase 6: Integration Testing & Performance Validation

**Purpose**: 全ユーザーストーリーの統合検証とパフォーマンス測定

- [x] T056 [P] Create integration test script in tests/integration/test_full_flow.sh (run `soundtrack init` → `soundtrack start --daemon` → wait 5 minutes → `soundtrack status --format json` → verify running → `soundtrack stop`)
- [x] T057 Create 2-hour stress test in tests/integration/test_performance.py (start soundtrack, measure CPU/memory every 10 minutes for 2 hours, verify CPU < 15% average, memory < 500MB, no audio dropouts)
- [x] T058 [P] Create LUFS measurement script in tests/integration/measure_lufs.sh (record 10 minutes of audio output with sox, measure loudness with sox loudness command, verify -12 to -10 LUFS range)
- [x] T059 Create 24-hour memory leak test in tests/integration/test_memory_leak.py (run 2-hour session 12 times sequentially, verify memory usage does not increase between sessions)

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: 全ユーザーストーリーに影響する改善

- [ ] T060 [P] Create comprehensive FAQ.md in docs/ (common questions: how to change tempo, how to add custom patterns, how to reduce CPU usage)
- [ ] T061 [P] Create architecture diagram in docs/ARCHITECTURE.md (visual flow: Python CLI → OSC → SuperCollider/TidalCycles, config.json → JSON Schema validation)
- [ ] T062 [P] Enhance TROUBLESHOOTING.md in docs/ (add sections for: no sound, high CPU, config errors, SuperCollider not starting)
- [ ] T063 Run quickstart.md validation (manually follow all steps from brew install to first playback, verify 30-minute completion time, update any outdated instructions)
- [ ] T064 [P] Add unit tests for config validation in tests/unit/test_config.py (test valid config, out-of-range values, invalid JSON, missing required fields)
- [ ] T065 [P] Add unit tests for PID management in tests/unit/test_utils.py (test create/read/delete PID file, handle invalid PID, handle missing PID file)
- [ ] T066 Code cleanup pass (remove commented code, ensure consistent formatting with black for Python, hlint for Haskell)
- [ ] T067 Security hardening (validate all user input in config.json, sanitize file paths, prevent command injection in subprocess calls)
- [ ] T068 [P] Create demo video or audio sample (record 5-minute sample of generated soundtrack, upload to docs/ or external hosting)
- [ ] T069 Update main README.md with badges (version, license, platform support), features list, quick start link to quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User Story 1 (P1): MVP - highest priority
  - User Story 2 (P2): Can start after Foundational, independent of US1 but builds on same config system
  - User Story 3 (P3): Can start after Foundational, independent of US1/US2 but adds to existing patterns
- **Integration Testing (Phase 6)**: Depends on completion of desired user stories (minimally US1 for MVP)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - **No dependencies on other stories** - MVP complete with US1 alone
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Enhances US1 config system but independently testable (can test config validation without running audio)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Adds to US1 patterns but independently testable (can test MIDI output without full audio stack)

### Within Each User Story

#### User Story 1 (P1)
1. CLI commands (T011-T015) can be developed in parallel with audio engine (T016-T023)
2. SuperCollider SynthDefs (T016-T019) can be developed in parallel with TidalCycles patterns (T020-T023)
3. Build phase scheduler (T024-T027) depends on CLI foundation (T013 start command)
4. Monitoring (T028-T029) can be developed in parallel with scheduler
5. Documentation (T030-T032) can be done in parallel with implementation or after

#### User Story 2 (P2)
1. Config validation (T033-T035) is independent and can start early
2. Dynamic reload (T036-T038) depends on US1 scheduler being complete
3. Advanced settings (T039-T040) can be done in parallel with validation
4. User guidance (T041-T042) can be done in parallel

#### User Story 3 (P3)
1. MIDI config (T043-T045) is independent and can start early
2. TidalCycles MIDI patterns (T046-T048) can be developed in parallel
3. Orchestra control (T049-T051) depends on scheduler from US1
4. Graceful degradation (T052-T053) depends on error handling from US1
5. Documentation (T054-T055) can be done in parallel

### Parallel Opportunities

**Setup (Phase 1)**:
- T003, T004, T005 can all run in parallel

**Foundational (Phase 2)**:
- T007, T008, T009, T010 can all run in parallel after T006 completes

**User Story 1**:
- T011, T012 can run in parallel
- T016, T017, T018 (SuperCollider) can run in parallel with T020, T021, T022 (TidalCycles)
- T030, T031, T032 (documentation) can run in parallel at any time during US1

**User Story 2**:
- T033 can run in parallel with T039, T041, T042

**User Story 3**:
- T043 can run in parallel with T047, T048, T054, T055

**Polish (Phase 7)**:
- T060, T061, T062, T064, T065, T066, T068, T069 can all run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all SuperCollider SynthDefs in parallel:
Task: "Create SuperCollider startup script in src/supercollider/startup.scd"
Task: "Implement bass drum SynthDef in src/supercollider/synthdefs.scd"
Task: "Implement JPverb hall reverb SynthDef in src/supercollider/synthdefs.scd"

# Launch all TidalCycles patterns in parallel:
Task: "Create TidalCycles boot script in src/tidal/Boot.hs"
Task: "Implement base drum pattern in src/tidal/Patterns.hs"
Task: "Implement polyrhythm helper functions in src/tidal/Polymeter.hs"

# Launch all documentation comments in parallel (after code exists):
Task: "Add detailed landscape imagery comments to all Python code"
Task: "Add detailed landscape imagery comments to all Haskell code"
Task: "Add detailed landscape imagery comments to all SuperCollider code"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. ✅ Complete Phase 1: Setup (T001-T005)
2. ✅ Complete Phase 2: Foundational (T006-T010) - **CRITICAL - blocks all stories**
3. ✅ Complete Phase 3: User Story 1 (T011-T032)
4. 🧪 **STOP and VALIDATE**: Test User Story 1 independently
   - Run `soundtrack init`
   - Run `soundtrack start`
   - Listen for 2 hours (or at least 30 minutes to verify auto-loop logic)
   - Verify low-frequency drum patterns, hall reverb, gradual build phases
   - Check CPU < 15%, memory < 500MB with `soundtrack status`
5. 🚀 Deploy/demo if ready - **You now have a working Man of Steel soundtrack generator!**

### Incremental Delivery

1. **Foundation** (Phase 1 + 2) → Core infrastructure ready
2. **MVP** (Phase 3) → User Story 1 complete → Test independently → **Deploy/Demo** (basic 2-hour soundtrack)
3. **Enhanced** (Phase 4) → Add User Story 2 → Test config customization independently → **Deploy/Demo** (users can now customize)
4. **Premium** (Phase 5) → Add User Story 3 → Test orchestra layer independently → **Deploy/Demo** (advanced users get richer soundscapes)
5. **Production** (Phase 6 + 7) → Integration tests + polish → **Final release**

### Parallel Team Strategy

With multiple developers:

1. **Team completes Setup + Foundational together** (5-10 tasks, essential foundation)
2. **Once Foundational is done:**
   - Developer A: User Story 1 (T011-T032) - Core soundtrack playback
   - Developer B: User Story 2 (T033-T042) - Config customization (can start immediately as it's mostly validation)
   - Developer C: User Story 3 (T043-T055) - Orchestra layer (can start MIDI setup immediately)
3. **Stories complete and integrate independently**
   - Each developer tests their story in isolation
   - Integration testing (Phase 6) confirms all stories work together

---

## Task Count Summary

| Phase | Task Count | User Story |
|-------|-----------|------------|
| Phase 1: Setup | 5 tasks | - |
| Phase 2: Foundational | 5 tasks | - |
| Phase 3: User Story 1 (P1) 🎯 | 22 tasks | US1 |
| Phase 4: User Story 2 (P2) | 10 tasks | US2 |
| Phase 5: User Story 3 (P3) | 13 tasks | US3 |
| Phase 6: Integration Testing | 4 tasks | - |
| Phase 7: Polish | 10 tasks | - |
| **Total** | **69 tasks** | **3 stories** |

**Parallel Opportunities**: 28 tasks marked [P] (40% of total can run in parallel within constraints)

**MVP Scope** (Recommended first delivery):
- Phase 1: Setup (5 tasks)
- Phase 2: Foundational (5 tasks)
- Phase 3: User Story 1 (22 tasks)
- **Total for MVP**: 32 tasks

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Japanese comments with landscape imagery required per FR-017
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- **Critical**: SuperCollider and TidalCycles must be installed before starting Phase 3
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All tasks include exact file paths for clarity
- 音源作成初心者向けの詳細コメントを徹底（コードの50%以上がコメント目標）
