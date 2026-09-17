# 스타터 팩 — AI Pilot 경진대회 신입 참가자용

> BT(행동트리) 문법도, BFM(공중전) 용어도 처음인 신입 팀원을 기준으로 쓴
> 문서 묶음이다. 다 읽고 나면 SDK 원본 문서(`../docs/`)를 바로 읽을 수 있는
> 정도를 목표로 한다.
>
> **규칙의 단일 진실은 항상 [`../docs/RULEBOOK.md`](../docs/RULEBOOK.md)다.**
> 여기 요약과 룰북이 어긋나면 룰북이 맞다(대회 공지로 개정될 수 있다).

## 이 폴더가 일반 SDK 문서와 다른 점

`../docs/` 는 주최측 원본 자료다 — 룰북(규칙의 단일 진실), REFERENCE(엔진 코드에서
자동 생성되는 어휘 표), MEASURED_BEHAVIOR(실측 물리 반응 표). 정확하지만 **이미
아는 사람을 위한 순서**로 쓰여 있다.

**이 폴더(`starter_pack/`)는 그걸 신입이 읽을 수 있는 순서·설명으로 풀어쓴 것 +
실제로 트리를 만들고 배터리를 돌려보며 얻은 실전 경험**이다. 후자는 원본 어디에도
없다 — 특히 [`06_lessons_from_the_trenches.md`](06_lessons_from_the_trenches.md)를
꼭 읽을 것.

> 이 팩은 한 참가팀이 직접 겪은 것을 정리해 기여한 자료를 주최측이 검수·보강해
> 배포하는 것이다. 규칙 요약은 룰북과 대조했고, 실전 로그는 그 팀의 실제 기록이다.

## 읽는 순서

| # | 문서 | 언제 읽나 |
|---|---|---|
| 1 | [01_setup_and_enrollment.md](01_setup_and_enrollment.md) | 참가 자격 확인 → SDK 설치 → 첫 매치 실행까지 |
| 2 | [02_rulebook_essentials.md](02_rulebook_essentials.md) | 대회 구조·매치 규칙·판정 기준의 핵심 요약 |
| 3 | [03_behavior_trees_101.md](03_behavior_trees_101.md) | BT 문법을 처음부터(selector/sequence/commit 등) |
| 4 | [04_bfm_basics.md](04_bfm_basics.md) | 공중전 용어(ATA/AA/HCA, 1서클/2서클, 요요 등) |
| 5 | [05_first_tree_walkthrough.md](05_first_tree_walkthrough.md) | `starter.yaml` 한 줄씩 해설 + 검증/실행 실습 |
| 6 | **[06_lessons_from_the_trenches.md](06_lessons_from_the_trenches.md)** | **실제로 트리를 만들며 겪은 일 — 뭘 틀렸고, 어떻게 알아챘고, 뭘 배웠나** |
| 7 | [07_common_mistakes_checklist.md](07_common_mistakes_checklist.md) | 제출 전 마지막 점검 체크리스트 |
| 8 | [08_glossary_and_resources.md](08_glossary_and_resources.md) | 용어 사전 + 외부 참고 링크 |
| 9 | [09_sample_red_opponent.md](09_sample_red_opponent.md) | 스파링용 5분기 예제 `red_basic.yaml` 해설 + 실측 |

처음이라면 1→5까지 순서대로, 그다음 6번을 반드시 읽고, 7번을 제출 전 습관으로
삼을 것. 8·9번은 필요할 때 찾아보는 참조용이다.

## 5분 안에 첫 매치까지 (바쁘면 이것만)

```bat
py -3.14 -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python tools\selfcheck.py

copy examples\starter.yaml my_agents\my_agent.yaml
python tools\validate_agent.py my_agents\my_agent.yaml
python scripts\run_match.py --scenario headon --seed 1 ^
  --blue my_agents\my_agent.yaml --red examples\red_basic.yaml --analyze
```

자세한 설명은 [01_setup_and_enrollment.md](01_setup_and_enrollment.md) 참고.

## 함께 보면 좋은 것

- [`../examples/`](../examples/) — 아키타입 예제 4종. `starter`(문법 기초) →
  `red_basic`(5분기 스파링 상대, [9장](09_sample_red_opponent.md) 해설) →
  `energy_fighter`(요요 2국면) → `textbook_headon`(컨트롤존 진입/유지 분리) →
  `doctrine_regulator`(교리 파라미터 예). 전부 주석이 달려 있다 — 왜 그 값인지
  읽는 연습으로 좋다.
- **자기 팀의 튜닝 기록을 남길 것.** 이 팩의 6장은 한 팀이 남긴 실측 기록을
  재구성한 것이다. "무엇을 바꿨고, 다음 배터리에서 무엇이 달라졌나"를 같은
  형식으로 쌓으면 팀 전체의 학습 곡선이 빨라진다.

---

*이 스타터 팩은 `../docs/RULEBOOK.md`(2026-08-24 개정 반영본)·`../docs/REFERENCE.md`·
`../docs/MEASURED_BEHAVIOR.md`와 실제 매치 기록을 근거로 작성됐다. 규칙이 개정되면
이 문서들도 갱신이 필요하다 — 룰북과 어긋나면 룰북이 맞다.*
