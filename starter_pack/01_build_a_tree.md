# 1. 트리 만들기 — 문법, 기하, 첫 두 트리

[← 목차](README.md) · 다음: [2. 리플레이로 고치기](02_debug_with_replays.md)

## 1. 트리 설계를 바꾸는 규칙 일곱 가지

전문은 [룰북](../docs/RULEBOOK.md)이다. 트리를 짤 때 판단이 달라지는 것만 추리면 이렇다.

| 규칙 | 트리에 주는 뜻 | 룰북 |
| --- | --- | --- |
| 피해는 **ATA 계단**으로 정해지고 거리 계수가 없다(500–3,000ft 안이면 균일) | 붙는 것보다 기수를 맞추는 쪽이 이긴다 — 1,800ft 정조준이 900ft 빗나간 조준보다 아프다 | §4 |
| 예선 3라운드(`butterfly`)·4라운드(`back_to_back`)는 바깥 계단이 늦게 열린다 — 10~20° 는 60초, 20~30° 는 180초부터 | 초반엔 10° 안에 넣어야 맞는다. 경과 시간은 `elapsed` 조건으로 볼 수 있다 | §4 |
| 하드덱(1,000ft 미만)·실속(100kt 미만 누적 10초)은 즉시 패, 기록 HP 0 | 안전 분기를 맨 위에 둔다 | §5 |
| 300초 동안 양측 피해가 0 이면 **쌍방 패**(둘 다 0점) | 도망만 다니는 트리는 무승부도 못 얻는다 | §5 |
| 적 HP·내가 준 피해는 트리에 보이지 않는다 | 적 상태는 기하(aspect·ATA·거리·접근율·에너지 차)로만 추정한다 | §6 |
| 범위 밖 값·미지 키는 제출 거부 | 제출 전 `tools/validate_agent.py` | §10 |
| 결선 진출 대전은 `neutral_duel` — 3,000ft 측방 대향 출발, 양측 대칭 | 첫 교차(머지)를 어떻게 넘기느냐가 출발점이다 | §3 |

## 2. 문법 — 노드 일곱 개

트리는 20Hz(0.05초)마다 맨 위부터 평가된다. 어휘(조건·액션 키·기본값·허용 범위) 전체는
[REFERENCE](../docs/REFERENCE.md) 에 있다.

| 노드 | 뜻 |
| --- | --- |
| `selector` | 위에서부터 처음 **성공**하는 자식 하나만 실행 — if / elif 체인. 순서가 곧 우선순위 |
| `sequence` | 자식이 **전부** 성공해야 성공 — 보통 `[조건…, 액션]` |
| `condition` | 참/거짓 검사. `condition: merged` 또는 `condition: {name: merged, range_ft: 3000}` |
| `action` | 조종 명령 — `pursuit`(조준점 기하)와 파라미터 |
| `inverter` | 조건의 참/거짓을 뒤집는다. **조건에만** 씌운다(액션에 씌우면 명령이 덮어써진다) |
| `commit` | 들어간 뒤 `duration_s` 동안 이 가지를 붙잡고, 끝나면 `cooldown_s` 동안 재진입을 막는다 |
| `cooldown` | 가지가 끝난 뒤 `wait_s` 동안 재진입을 막는다 |

알아둘 동작 셋:

- **명령 전환에는 0.3초 히스테리시스가 있다**(최상위 `dwell_s` 로 조정). 조건이 경계에서 매 tick 뒤집혀도
  새 명령은 직전 전환 후 0.3초가 지나야 채택된다. 그래도 경계 근처를 맴도는 분기는 몇 초 간격으로 들락거린다
  — 그때 `commit` 이나 `cooldown` 을 쓴다(`examples/energy_fighter.yaml` 에 둘 다 있다).
- **`commit` 은 형제의 우선순위를 이기지 못한다.** 붙잡는 것은 그 가지 안의 명령이고, selector 에서 그보다
  위의 형제가 참이 되면 그 형제가 실행된다. 반대로 맨 위 가지를 `commit` 으로 감싸면 붙잡는 동안 그 아래
  전부(사격 포함)가 막힌다.
- **부정은 반대말이 아니다.** `inverter` 로 감싼 `one_circle` 은 두 기체가 모두 직선으로 접근하는 국면에서도
  참이다 — 2서클을 원하면 `two_circle` 을 쓴다. 거리 대역(예: 1,500–3,000ft)은 문턱 두 개를 `inverter` 로
  조합한다(REFERENCE 「조건 쓰는 법」).

## 3. 조건이 실제로 뜻하는 기하

각도 셋은 0° 의 뜻을 외워 둔다.

| 각 | 무엇 | 0° | 180° |
| --- | --- | --- | --- |
| ATA | 내 기수 → 적 방향 | 정조준 | 적이 등 뒤 |
| AA (aspect) | 적 꼬리 기준 내 위치 | 내가 적 바로 뒤 | 내가 적 기수 정면 |
| HCA | 두 기체 종축 사이 | 같은 방향 | 정면 대향 |

**함정 — "AA 가 크면 수세"로 읽으면 틀린다.** AA 가 큰 상황은 둘이다: 적이 내 뒤에서 나를 겨누는 수세(HCA
작음)와, 서로 마주 보고 다가오는 헤드온(HCA 큼). `foe_threat` 와 `is_defensive` 는 **같은 조건**(aspect 가
기준값 초과)이라 헤드온에서도 참이다. 수세만 잡으려면 헤드온을 먼저 분리한다.

```yaml
- sequence:                                   # 헤드온은 따로 — 방어보다 위에 둔다
    - condition: {name: is_head_on, hca_deg: 150}
    - action: {pursuit: pure, mode: stable, name: headon_stable}
- sequence:                                   # 여기까지 내려오면 AA 가 큰 상황 = 수세
    - condition: {name: is_defensive, aspect_deg: 150}
    - condition: {name: merged, range_ft: 6000}
    - action: {pursuit: lag, g_burst: 0.6, name: break_defense}
```

`examples/textbook_headon.yaml` 이 이 순서다. 한 가지 안에서 거르려면 방어 조건 뒤에
`inverter: {condition: {name: is_head_on}}` 을 넣는다. 방어 분기에 거리 조건(`merged` 등)을 함께 거는 것은
그대로 유효하다 — 각도만 보면 멀리 있는 적에게도 반응한다.

**`pursuit` 는 조준점이지 기동이 아니다.** lag 조준점은 적 **꼬리 쪽** 뒤(`lag_dist_ft`)다. 수세에서 그 점을
겨누면 위협 쪽으로 꺾는 브레이크가 되지만, 헤드온에서는 그 점이 내 시선 연장선 위에 있어 **적을 향해 똑바로**
날게 된다. 분기 이름(`break_defense`)은 기동을 바꾸지 않는다.

**이탈(`extend`)과 런다운(`rundown`)은 짝이다 (2026-10).** `extend` 는 적 반대 방향으로 최대 추력으로
벌어지고, `rundown` 은 `lead` 조준에 추력만 최대로 고정한다. 다른 추격은 교리상 전투속도 상한(375 KCAS)을
넘으면 감속하므로, 이탈하는 적은 `rundown` 이 있어야 따라잡는다. 판정은 그대로라(룰북 §5) 이탈만으로는
이기지 못한다 — 300초 무피해는 쌍방 패, 피해가 있으면 HP 선두 승이다. 이탈은 역습·재진입을 위한 수단이다.
`extend` 는 **경기당 누적 60초**까지다. 다 쓰면 액션이 실패해 다음 가지로 넘어가고 `commit` 잠금도 풀리므로,
이탈 가지 뒤에 싸우는 가지를 남겨 둘 것(룰북 §10.4). 쓴 시간은 `--analyze` 출력의 `extend 누적` 으로
확인한다([2장](02_debug_with_replays.md) §3).

**1서클/2서클은 선회 방향으로 판정한다.** `one_circle` 은 두 기체가 반대 방향으로 돌며 원 하나를 공유하는
국면(반경 승부), `two_circle` 은 같은 방향으로 도는 국면(기수 지향률 승부)이다. 한쪽이라도 직선이면 둘 다
거짓이다.

## 4. 첫 트리 — `examples/starter.yaml`

파일을 열어 놓고 읽는다. 분기 넷, 위가 먼저다.

1. `recover_altitude` — 고도 4,500ft 아래면 상승 회복
2. `gun_track` — 사거리 3,000ft·ATA 30° 안이면 `pure` 로 조준
3. `lead_pull` — 기수가 적에서 60° 넘게 벗어나면 `lead` 로 당김
4. `chase` — 그 외에는 `pure` 추격

회복 분기가 `aim_above_ft: 4000` 과 `g_burst: 0.8` 을 **함께** 쓰는 이유: 지령 G 는 기수 → **조준점**
각도에 비례한다(룰북 §10.1). 조준점을 위로 옮겨야 오차가 생겨 당기고(`aim_above_ft`), 천장을 올려야 그
오차만큼 세게 당긴다(`g_burst`, 0 이면 지속 봉투까지만). 적 고도와 무관한 절대 고도를 겨누려면
`aim_alt_ft` 를 쓴다.

방어도 에너지 관리도 없는 문법 학습·기준선용이다.

## 5. 두 번째 트리 — `examples/red_basic.yaml`

분기 다섯: `recover_altitude`(안전) → `break_defense`(방어: `foe_threat` + 5,000ft 이내) → `gun_track`(사격)
→ `lead_pull`(재조준) → `default_chase`(기본). 돌려 보라.

```bat
python scripts\run_match.py --scenario headon --seed 1 ^
  --blue examples\red_basic.yaml --red examples\starter.yaml
```

블루(RedBasic)가 167.8초에 격추승한다. `replays\` 의 디브리프 그림에서 Starter(빨강) HP 가 깎인 시각을
Health 패널로 찾고, 그 시각에 오른쪽 아래 노드 간트의 블루 막대가 무엇인지 보라 — 대부분 `gun_track` 이
아니라 `break_defense` 다(Starter 가 잃은 HP 의 83%, `gun_track` 은 11%). 콘솔의 노드 점유 상위 4개에는
`gun_track` 이 들지도 못한다. §3 의 함정 그대로다: 헤드온 머지에서 `foe_threat` 가 참이라 방어 분기가 사격
분기보다 먼저 걸리고, lag 조준점이 정면이라 그 "방어"가 실제로는 사격을 하고 있다.

과제 둘 — 매번 같은 시드로 돌려 전후를 비교한다(결정론이라 차이는 온전히 수정 탓이다).

1. **방어 분기에서 헤드온을 분리한다**(§3 패턴). 머지에서 어느 노드가 쏘는지 그림이 바뀌는지 본다. 성적이
   좋아지는지는 따로 잰다 — 이름을 의도대로 맞추는 것과 이기는 것은 다른 문제다([02장](02_debug_with_replays.md) §5 의 A/B).
2. **`recover_altitude` 를 `commit`(`duration_s: 5`, `cooldown_s: 2`)으로 감싼다.** 이 분기의 들락거림이
   줄어드는지, 붙잡는 5초 동안 사격 기회를 잃지는 않는지 노드 간트로 확인한다.

## 6. 연습 — 실전 형식으로

결선 진출을 정하는 대전은 `neutral_duel` 이고, 대진마다 시드 4종으로 진영을 번갈아 4경기를 치른다(룰북 §3).
로컬에서는 배치 모드로 같은 형식을 흉내 낸다. 한 줄에 `상대/내진영` 을 적은 파일을 만들고:

```text
red_basic/blue
red_basic/red
energy_fighter/blue
energy_fighter/red
```

```bat
python scripts\run_match.py --roster my_roster.txt --opponents-dir examples ^
  --scenario neutral_duel --seed 1 --blue my_agents\my_agent.yaml --no-acmi
```

끝에 `합계: n승 n무 n패` 가 찍힌다. 시드를 바꿔 여러 번 돌린다 — 결과는 진영보다 시드에 더 크게 흔들린다
(룰북 §3: 시드만 바꾸면 승자 뒤집힘 26.0%, 진영만 바꾸면 13.4%). 배치 모드는 실시간 한계가 3,600초라 느린
PC 에서도 경기가 잘리지 않는다([02장](02_debug_with_replays.md) §1).

훈련센터의 4국면(`headon`·`perch_offense`·`perch_defense`·`neutral`)은 약점 진단에 쓴다 — 예컨대 수세 탈출을
고쳤으면 `--scenario perch_defense` 로 확인한다.

동봉 예제 다섯은 스파링 상대다. 파라미터는 전부 **일부러 최적이 아니고**, 무엇이 약한지 파일 머리 주석에 적혀
있다.

| 예제 | 볼 것 |
| --- | --- |
| `starter` | 기준선 |
| `red_basic` | 우선순위 다섯 단계 — §5 |
| `energy_fighter` | `cooldown` 으로 감싼 에너지 회복, `commit` 으로 감싼 로우 요요 |
| `textbook_headon` | 헤드온 분리, `mode: stable` / `control_zone` |
| `doctrine_regulator` | `doctrine:` 블록(교리 setpoint 조정) |
