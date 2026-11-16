# ACMI 필드 레퍼런스 — 측정값과 계층 의사결정 메시지

리플레이(`.acmi`, Tacview 텍스트 포맷)에 기체마다 매 프레임 기록되는 속성의 단위·의미·발생 조건.
측정값은 속성 하나에 값 하나로, 계층별 결정(`L1`/`L2`/`L3`)은 계층당 문자열 하나로 묶여 기록된다.
SDK 에는 `docs/ACMI_MESSAGES.md` 로 동봉된다.

- 기록 지점: `aircombat/debrief/acmi.py` 의 `flight_attrs()`·`combat_attrs()`·`control_attrs()` — 결정 문자열은 `None` 값을 생략한다.
- 값 산출 지점: L1 = `aircombat/tactics/` BT, L2 = `aircombat/guidance/bfm_guidance.py` 의 `audit` dict, L3 = `aircombat/control/limiter.py` 포화 플래그.
- 조립: `aircombat/engine/match.py` `_log_frame()` (파일·실시간 공용 포맷).

## 측정 필드와 단위

| 필드 | 단위·형식 | 뜻 |
| --- | --- | --- |
| `T` | `경도\|위도\|고도\|롤\|피치\|요` | 위치·자세. **고도는 m**, 각도는 deg |
| `HDG` | deg | 기수 방위 |
| `CAS` | **m/s** | 교정 대기속도. ACMI 스펙이 m/s 라 kt 는 ×1.944 — kt 로 읽으면 정상 속도가 실속 직전처럼 보인다 |
| `Distance` | ft | 두 기체 사이 3차원 거리 |
| `ATA` | deg | 내 기수 → 적 방향 (0 = 정조준). Gun WEZ 판정 각 |
| `AA` | deg | 적 꼬리 기준 내 위치 (0 = 적 바로 뒤, 180 = 적 기수 정면) |
| `HCA` | deg | 두 기체 종축 사이 각 (0 = 같은 방향, 180 = 정면 대향) |
| `RollOff` | deg | 리프트 벡터를 적 **현재 위치**에 맞추려면 더 굴려야 할 롤 각 (관찰용 — 아래 `dphi` 와 대비) |
| `ClosureRate` | kt | 접근율 (+접근 / −이탈) |
| `Health` | HP 0~100 | |
| `InWEZ` | `True` / `False` | **이 기체가** 상대를 Gun WEZ 안에 두었나 — 엔진의 데미지 판정 그 자체라 트리가 무엇을 하고 있었는지와 무관하다. 아직 열리지 않은 계단(10~20° 는 60 초 전, 20~30° 는 180 초 전)이면 `False`(룰북 §4 — 결선 진출 풀리그부터 전 시나리오, 그 전에는 버터플라이·등 맞댐만). 오버타임에는 완화된 WEZ 기준 |
| `Gtarget` | G | 조절 법칙이 지령한 하중배수 |
| `Gavail` | G | 순간 봉투 상한 — `min(구조 9G, 동압 G, AoA→G)` |
| `Gsustained` | G | 지속 봉투(Ps = 0) — 교전 내내 유지할 수 있는 값 |
| `Nz` | G | 실측 하중배수 (+ = 당김) |
| `AOA` · `Beta` | deg | 받음각 · 옆미끄럼각 |
| `Throttle` | 0~1 | 스로틀 지령. 0.5 = MIL, 0.5 초과 = 애프터버너 |
| `Roll/Pitch/YawControlInput` | −1~1 | 조종면 지령 |
| `Roll/Pitch/YawControlPosition` | −1~1 | 조종면 실제 위치 |
| `StepsElapsed` | `k/n` | 물리 스텝 진행 |

G 는 `Gavail`·`Gsustained`·`Nz` 를 **같이** 읽는다. "Gavail 은 9 인데 Nz 는 5" 는 결함이 아니라
순간 봉투와 지속 봉투의 차이다(룰북 §10.3). 그 위에서 `Gtarget` 과 `Nz` 사이에 남는 격차는 조절 법칙의
의도된 백오프다.

> **사이트에서 받은 리플레이**(룰북 §11.2): 본인 기체는 위 전 필드를 담고, **상대 기체는 측정값만**
> 담는다 — `L1`·`L2`·`L3`·`Gtarget`·조종 입력이 빠지고, `Throttle` 은 `AB=1|0`(애프터버너 점화
> 여부)으로 바뀐다. 로컬 `run_match` 리플레이는 양측 전 필드를 담는다.

## L1 — 전술 BT (20Hz)

형식: `L1=node=<전술명> pursuit=<추격유형> burst=<0.00~1.00>`

| 키 | 가능한 값 | 발생 조건 |
| --- | --- | --- |
| `node` | 아래 참조 | 현재 채택된 BT Action 노드의 `name`. dwell 히스테리시스: 새 명령이 나와도 직전 전환 후 0.3초(최상위 `dwell_s` 로 조정)가 지나야 채택 — 표기가 BT 판단보다 최대 그만큼 늦을 수 있다 |
| `pursuit` | `lead` | 적 미래 위치(`lead_time_s` 초 후) 조준 — 리드 추격 |
| | `pure` | 적 현재 위치 조준 — 퓨어 추격 |
| | `lag` | 적 뒤 `lag_dist_ft` 지점 조준 — 랙 추격 |
| | `extend` | 적 반대 방향(수평) 3만 ft 앞 지점 조준 + 최대 추력 — 이탈 (2026-10). 경기당 누적 60초, 다 쓰면 트리 다음 가지의 pursuit 로 바뀐다 |
| | `rundown` | `lead` 와 같은 조준 + 최대 추력 — 런다운 (2026-10) |
| `burst` | `0.00`~`1.00` | L1 의 g_burst — 지속↔순간 봉투 천장 보간 (0 = 보존, 1 = 전량). 어떤 값이든 조절 법칙을 통과한다 |

### `node` 에 올 수 있는 이름

`node` 는 **에이전트 YAML 의 action `name`** 이다 — 자유 문자열이라 목록이 닫혀 있지 않다.
`name` 을 생략하면 `<pursuit>` 또는 `<pursuit>+burst<값>` 으로 자동 생성된다(예: `lag+burst0.8`).
스크립트 상대기(`--red scripted:…`)는 L1 이 없고 `node` 자리에 기동명이 찍힌다:
`straight` / `turn` / `extend` / `break`.

이름은 **의도**이지 기동이 아니다 — 같은 `pursuit: lag` 도 기하에 따라 전혀 다른 기동이 된다
(헤드온에서는 적 꼬리 쪽 조준점이 내 시선 연장선 위라 사실상 정면 조준이다). 분기가 실제로 무엇을
했는지는 `ATA`·`Distance`·`InWEZ` 로 확인한다.

**기본 트리** (`config/tactics.yaml` — `run_match` 를 `--blue` 없이 실행할 때의 블루):

| 값 | 발생 조건 (우선순위순) |
| --- | --- |
| `break_defense` | `foe_threat`(aspect > 120° — 헤드온·수세 모두 참) → lag + `g_burst` 0.8 |
| `lag_reposition` | `overshoot_risk` — 과잉 접근율 → lag 로 재배치 |
| `lead_rundown` | `foe_extending` — 적 이탈 중 → lead + `g_burst` 0.8 |
| `gun_track` | `in_gun_envelope` — 건 WEZ 접근 기하 → pure 추적 |
| `lead_pull` | `nose_far` — 기수가 적에서 멂 → lead 당김 |
| `pure_default` | 위 조건 모두 불성립 시 폴백 |
| `default` | 첫 tick 이전 초기값 (매치 시작 직후 잠깐) |

## L2 — BFM 가이드 (60Hz)

형식: `L2=mode=<모드> gmode=<G조절상태> pwr=<파워상태> aim=<ft> dphi=<deg> lead=<s> lag=<ft>`

아래 임계값은 **교리 기본값**이다 — 에이전트의 `doctrine:` 블록으로 바꾸면 함께 움직인다
(교리 필드·범위는 `REFERENCE.md`).

### `mode` — L1이 지정하는 가이드 모드 (미지정 시 키 생략)

| 값 | 의미 |
| --- | --- |
| `stable` | 포인팅 추적 — 표적을 body forward 축에 정렬(수평 우선 롤 + 부호있는 pitch). 헤드온 노즈온 유지용 |
| `control_zone` | 컨트롤존 체류 — 파워를 접근율 조절기로 대체, 목표거리(`cz_range_ft`, 기본 2,500ft) 수렴 |

### `gmode` — G 조절 상태

| 값 | 발생 조건 |
| --- | --- |
| `regulate` | 기본 — 기수→**조준점** 각도 비례 획득 법칙 (멀수록 강하게, 조준 근접 시 백오프). 천장은 `g_burst` 가 지속↔순간 봉투 사이에서 결정 |
| `track_lock` | 건 추적 창(`track_rng_ft`/`track_ata_deg`, 기본 2,500ft/30°) 안에서 표적 LOS 회전율 추적 G가 비례 G를 초과 — 건 추적 하한 |
| `initial_pull` | 머지 진입 기하(aspect > `initial_pull_aspect_deg` 120°, 슬랜트 4,000–6,000ft) → 초기 당김(`initial_pull_g` 7G). 슬랜트 거리 = 고도차 포함 3D 직선거리 |
| `energy_backoff` | KCAS 가 파이팅 하한(325) 미만 → G를 낮춰 속도 보존 (다른 상태를 **덮어씀** — 최종 판정) |
| `stable_track` | `mode=stable` 일 때 고정 (pitch rate 명령의 등가 G) |

### `pwr` — 파워 스케줄 상태

| 값 | 스로틀 | 발생 조건 (우선순위순) |
| --- | --- | --- |
| `AB_entry` | AB | 원거리(슬랜트 > 12,000ft = 슬랜트 상한×2) + 진입속도(`entry_kcas` 465) 미달 → 진입 가속 |
| `closure_ctl` | MIL→idle 비례 | 근거리(<2,500ft)·후방(aspect<90°)·파이팅 하한 위에서 과잉 접근율 컷 (`closure_saddle_ft` 900ft 트레일로 수렴하는 깔때기) |
| `AB_accel` | AB | KCAS < 파이팅 하한(325) → 가속 |
| `decel` | 0.2 | KCAS > 파이팅 상한(375) → 감속 |
| `margin_regain` | AB→MIL 블렌드 | 상대 TAS 우위 75kt 미달 → 에너지 마진 회복 (50kt 이하는 full AB) |
| `MIL_hold` | MIL | 파이팅 대역 내 + 마진 충분 → 유지 |
| `control_zone` | 비례 조절 | `mode=control_zone` — range 오차→목표 접근율→파워 (위 스케줄 전체를 대체) |
| `extend_AB` / `rundown_AB` | AB | L1 `pursuit` 가 `extend`·`rundown` — 위 스케줄과 `control_zone` 을 모두 대체 (2026-10) |

### 조준 기하 수치 (범주형 아님 — 값이 있을 때만)

| 키 | 의미 |
| --- | --- |
| `aim` | 실적용 조준점 수직 오프셋 [ft] (+위/−아래; L1 명시값 > stable/control_zone 은 0 > 머지 진입 기하 시 교리 자동 `lv_above_ft`(750) > 0) |
| `dphi` | 리프트벡터 배치 롤 증분 [deg] — 당김(G)은 양력 방향(body −z축)으로만 걸리므로 롤로 리프트벡터를 조준점에 정렬한 뒤 pitch로 당긴다. `dphi` = 현재 자세에서 추가로 굴릴 롤 각(0 근처 = 이미 정렬). 측정값 `RollOff` 와 같은 수식이지만 `RollOff` 는 적 현재 위치 기준 순수 LOS 판(lead/lag·수직 오프셋 없음) — 둘의 차이가 조준 전략의 효과를 보여준다 |
| `lead` | lead 예측시간 [s] (L1 `lead_time_s` 또는 기본 1.5) |
| `lag` | lag 후방거리 [ft] (L1 `lag_dist_ft` 또는 기본 1,500) |

## L3 — 오토파일럿 리미터 (120Hz)

형식: `L3=lim=<축조합|->`

| 값 | 발생 조건 |
| --- | --- |
| `-` | 어느 축도 포화 안 됨 — 리미터 개입 없음 |
| `P` / `Q` / `R` 및 조합 (`PQ`, `QR`, `PQR` 등) | 해당 body축 각속도(P=롤·Q=피치·R=요 rate) 명령이 리미터 상한 초과 → 클램프 중. `Q` 포화가 G 상한(코너 플래토) 도달의 육안 지표 |

## 해석 시 주의

- **L1 `pursuit` 는 명령값이다.** `mode=control_zone` 에서 근접+접근 시 가이던스가 내부적으로 lag 편향을 걸지만 L1 표기에는 반영되지 않는다 — 이때 `lag` 거동인데 `pursuit=pure` 로 보일 수 있다.
- `gmode=energy_backoff` 는 다른 gmode 판정 후 **최종 덮어쓰기**라, 그 프레임의 G에는 백오프 이전 법칙도 함께 반영되어 있다.
- **`Gavail` 은 2026-09-06 부터 실측 받음각을 반영한다.** 그전에는 속도만의 함수였고, "Gavail 9 인데 Nz 6" 의 원인은 JSBSim 내장 FLCS 와의 이중 루프였다(우회 완료).
- 각도 정의는 BEM 정합(D7): `ATA` = 내 기수(boresight)↔LOS, `AA` = 적 종축 기준, `HCA` = 양 기체 종축 사이 각. **`AA` 만으로는 헤드온과 수세를 가르지 못한다** — 둘 다 AA 가 크다. `HCA` 가 크면 헤드온, 작으면 수세다.
