# 이부프로펜 합성 경로·조건·수율 모델 실행 결과 보고서

## 요약

이 보고서는 이부프로펜(ibuprofen)을 목표로 한 합성 경로·조건·수율 도구 실행 결과를 정리한다. 현재 저장된 실행 상태에서 가장 중요한 사실은 두 가지다. 첫째, 프로젝트의 입력 SMILES가 이름으로는 이부프로펜이지만 실제 구조는 표준 이부프로펜과 다르다. 둘째, 경로 조건 수율 관련 핵심 모델 실행이 중단·실패·보류되어 있어, 현재 결과를 이부프로펜 성능으로 해석할 수 없다. 따라서 본문은 문헌 합성 경로를 참고 정보로 함께 제시하고, 모델 출력은 “관측 사실”과 “문헌/실험 사실”을 구분해 기록한다.

---

## 1. 서론

1.1 목적을 간단히 쓰면, 이부프로펜을 대상 분자로 하는 역합성·조건 추천·수율 예측 도구를 실행한 결과를 검증 가능한 증거 중심으로 정리하는 것이다.  
1.2 범위는 프로젝트 저장소 `results/ibuprofen/`의 원시 상태 파일, 모델 원시 산출물, 로컬 API 상태 로그, 그리고 보너스 폴더의 독립 실행 기록을 바탕으로 한다.  
1.3 해석 원칙은 다음과 같다. 점수·정책확률·순위는 실험 수득률이나 성공 확률로 해석하지 않는다. DRFP 지문 생성과 수율 회귀는 서로 다른 기능으로 다룬다. placeholder, 누락, 오류는 임의로 채우지 않는다.

---

## 2. 입력 분자 검증

2.1 프로젝트 입력 파일 `results/ibuprofen/input.json`은 이름을 “이부프로펜(ibuprofen)”으로 지정했지만 SMILES는 `CC(C)Cc1ccccc1C(C)C(O)C(=O)O`이다.  
2.2 이 SMILES는 RDKit으로 유효성이 확인되었고, canonical SMILES도 동일하게 `CC(C)Cc1ccccc1C(C)C(O)C(=O)O`로 기록돼 있다. 관련 증거는 `results/ibuprofen/smiles_validation.json`이다.  
2.3 그러나 이 SMILES는 기준 이부프로펜 구조 `CC(C)Cc1ccc(cc1)[C@@H](C)C(=O)O`와 다르다. 표준 이부프로펜은 분자식 C13H18O2, 분자량 약 206.28 g/mol인 반면, 프로젝트 입력은 분자식 C14H20O3, 분자량 약 236.31 g/mol로 계산된다. 이 차이는 `results/ibuprofen/smiles_validation.json`, `results/ibuprofen/analysis_prep_report.json`, `results/ibuprofen/summary.json`에서 모두 일관되게 나타난다.  
2.4 따라서 현재 저장된 프로젝트 입력을 그대로 쓴 역합성 결과는 표준 이부프로펜의 결과로 오인해서는 안 된다. 이 점은 SKILL.md와 프로젝트의 기존 주의 기록에도 명시돼 있다.

2.5 표 1은 입력 SMILES와 표준 이부프로펜 구조를 비교한 것이다.

| 항목 | 프로젝트 입력 SMILES 기반 계산 | 표준 이부프로펜(기준 구조) |
|---|---|---|
| SMILES | `CC(C)Cc1ccccc1C(C)C(O)C(=O)O` | `CC(C)Cc1ccc(cc1)C(C)C(=O)O` |
| 분자식 | C14H20O3 (계산값) | C13H18O2 |
| 분자량 | 약 236.31 g/mol | 약 206.28 g/mol |
| 입력 이름 | ibuprofen / 이부프로펜 | ibuprofen |
| 구조 일치 여부 | 불일치 | 기준 구조 |

출처: `results/ibuprofen/input.json`, `results/ibuprofen/smiles_validation.json`, `results/ibuprofen/analysis_prep_report.json`, `results/ibuprofen/summary.json`.  
주의: 프로젝트 입력은 이름이 이부프로펜이라도 구조가 다르므로, 아래 모델 실행 결과는 “이 입력 구조에 대해 나온 출력”으로 읽어야 한다.

---

## 3. 도구 실행 상태 요약

3.1 전체 실행 상태는 `results/ibuprofen/raw/program_run_status.json`과 `results/ibuprofen/raw/program_status.json`에 기록돼 있다.  
3.2 핵심 도구의 상태는 다음과 같이 구분된다.

- AiZynthFinder: 실행 완료, 258개 경로 생성, 해결 경로 0개. 입력 구조는 `results/ibuprofen/raw/aizynth_summary.json`의 `target_smiles`와 동일.
- SynthEx: 오프라인 데모 모드로 실행 완료. 1개 전략, 1개 경로, 1개 단계. critic resolved는 true로 기록.
- ASKCOS: 원격 API 429 Too Many Requests로 차단. 로컬 `localhost:9100` 연결도 거부되어 실행되지 않음.
- Parrot: 실행 완료, top-15 예측 출력 존재. 그러나 `program_status.json`에는 반응 ID AZ-S1부터 AZ-S30까지 대부분의 행이 없다고 기록돼 있다.
- RXN Yield: 추론 스크립트는 존재하지만 실행 결과 파일이 없음. 상태는 not_run.
- DRFP: 2048비트 지문 생성 자체는 완료. 단, 경로 단계 ID와 지문 ID가 맞지 않는다는 스키마 오류가 남아 있고, 수율 예측이 아니라 지문 생성만 수행한 것으로 기록됨.

3.3 표 2는 도구별 상태를 정리한 것이다.

| 도구 | 실행 상태 | 출력 존재 | 범위/모드 | 주요 제약 |
|---|---|---|---|---|
| AiZynthFinder | completed | 있음 | full_search | 경로 258개 생성, 해결 0 |
| SynthEx | completed | 있음 | offline_demo | 데모 모드, 1단계 경로 |
| ASKCOS | blocked_auth | 없음 | not_run | 원격 429, 로컬 연결 거부 |
| Parrot | completed | 있음 | full_run | top-15 출력, 다수 반응 행 부재 |
| RXN Yield | not_run | 없음 | smoke_test_script_exists_but_not_executed | 결과 파일 부재 |
| DRFP | completed | 있음 | safe_smoke | 지문만 생성, 수율 예측 아님 |

출처: `results/ibuprofen/raw/program_run_status.json`, `results/ibuprofen/raw/program_status.json`.

3.4 ASKCOS 관련 로컬 상태 파일의 상세 근거는 `results/ibuprofen/raw/askcos_local_run_status.json`이다. 실패 사유는 `ConnectionError`로, `localhost:9100` 건강 검사 연결에 실패한 것으로 기록돼 있다.  
3.5 API 일시 중단과 관련된 세션 상태는 `results/ibuprofen/api_interrupt_status.json`과 `results/ibuprofen/api_status.json`에 남아 있다. 여기서는 네트워크·API 의존 도구 실행이 차단됐고, RDKit 기반 SMILES 검증과 로컬 스크립트 검사만 진행됐다고 기록돼 있다.

---

## 4. 합성 경로 결과

4.1 AiZynthFinder는 `results/ibuprofen/raw/aizynth_summary.json` 기준 258개 경로를 생성했지만, 재고 기반 해결 경로는 0개다. `is_solved`는 false, `search_result`는 `routes_generated_but_not_solved`로 기록돼 있다.  
4.2 원시 경로 반응 목록은 `results/ibuprofen/raw/route_reactions.json`에 있다. 반응 ID는 AZ-S1, AZ-S2, … 형태로 나열되며, 대부분 `supported_reaction_class`가 `0.0 Unrecognized`로 적혀 있다.  
4.3 즉, 이번 실행에서 AiZynthFinder가 내놓은 것은 “후보 경로와 반응 단계 목록”이지, 표준 이부프로펜을 완결하는 검증된 합성 순서가 아니다.

4.4 SynthEx 출력은 `results/ibuprofen/raw/synthex_raw.json`에 있다. 단일 단계 분해 제안이며, 반응 SMILES는 다음과 같이 기록돼 있다.

- `CC(C)Cc1ccccc1C(C)C(O)C(=O)O>>CCC(O)C(=O)O.CC(C)Cc1ccccc1`

이 출력은 오프라인 데모 범위의 1단계 제안이며, 표준 이부프로펜 완전 합성 경로로 해석할 수 없다. 또한 `rendered.solved`는 false다.

4.5 SynthEx의 분해 제안은 그림으로 표현하면 개념적으로 아래와 같은 단일 결합 분해 수준이다.

- front: `CC(C)Cc1ccccc1C(C)C(O)C(=O)O`
- back 1: `CCC(O)C(=O)O`
- back 2: `CC(C)Cc1ccccc1`

이 그림을 완결 합성 경로로 제시해서는 안 된다. 현재는 “모델이 어떤 결합을 끊는 후보를 제안했는지”를 보여주는 수준이다.

4.6 표 3은 AiZynthFinder와 SynthEx의 경로 관련 사실을 요약한 것이다.

| 도구 | 경로 수 | 해결 경로 수 | 데모/범위 | 비고 |
|---|---|---|---|---|
| AiZynthFinder | 258 | 0 | full_search | 재고 해결 없음, 반응 클래스 대부분 Unrecognized |
| SynthEx | 1 | 0(단계 해결 false) | offline_demo | 1단계 분해 제안, 완결 경로 아님 |

출처: `results/ibuprofen/raw/aizynth_summary.json`, `results/ibuprofen/raw/synthex_raw.json`, `results/ibuprofen/raw/route_reactions.json`.

---

## 5. 반응 조건 결과

5.1 반응 조건 후보로는 Parrot 출력과 ASKCOS 시도가 있었으나, 온전한 대응 조건으로 채택할 수 있는 형태는 갖춰져 있지 않다.

5.2 Parrot 원시 파일은 `results/ibuprofen/raw/parrot_raw.csv`이다. 여기에는 반응 SMILES와 top-1부터 top-15까지의 용매·시약·점수가 들어 있다. 다만 `program_status.json`에는 AZ-S1부터 AZ-S30까지의 대부분 반응 ID에 대해 “no rows”라고 기록돼 있다. 즉, Parrot 출력 파일이 존재하더라도 이번 프로젝트의 경로 반응과 1:1로 연결된 조건으로 확인하기 어렵다.

5.3 표 4는 Parrot top-15 예측에서 관찰된 값 일부를 옮긴 것이다. 이때 점수는 순위 점수이며 실험 조건 성능이나 수율로 해석하지 않는다.

| 순위 | Parrot 용매 | Parrot 시약 | Parrot 점수 |
|---|---|---|---|
| top-1 | - | O=S(=O)(O)O | -1.7179 |
| top-2 | CO | O=S(=O)(O)O, O=C([O-])O.[Na+] | -2.0372 |
| top-3 | CO | CC(=O)Cl | -2.3245 |
| top-4 | CO | Cc1ccc(S(=O)(=O)O)cc1 | -3.0678 |
| top-5 | O | O=S(=O)(O)O | -3.6916 |
| top-6 | CCOCC | O=S(=O)(O)O | -4.4222 |
| top-7 | CO | O=S(=O)(O)O, O=C([O-])O.[Na+] | -4.5207 |
| top-8 | O | O=S(=O)(O)O | -4.7333 |
| top-9 | - | O=S(=O)(O)O, O=C([O-])O.[Na+] | -5.7739 |
| top-10 | - | O=S(=O)(O)O, O | -5.8894 |
| top-11 | CCOCC | Cl | -6.2627 |
| top-12 | CO | O=S(=O)(O)O | -6.2993 |
| top-13 | CCOCC | O=S(Cl)Cl | -6.4423 |
| top-14 | O | O=S(Cl)Cl | -6.9261 |
| top-15 | CO | O=S(=O)(O)O, O=C([O-])[O-].[Na+].[Na+] | -7.0257 |

출처: `results/ibuprofen/raw/parrot_raw.csv`.

5.4 ASKCOS는 `results/ibuprofen/raw/askcos_local_run_status.json` 기준 서비스 불가 상태로 끝났다. 따라서 conditions_top3.csv는 “모델 실행 후 작성”로만 표기된 빈 틀이다. 즉, 실제 조건 표를 채울 수 있는 ASKCOS 결과는 없다.

5.5 표 5는 조건 관련 파일의 실제 상태를 정리한 것이다.

| 파일/출처 | 실제 값 | 해석 |
|---|---|---|
| Parrot raw CSV | top-15 용매/시약/점수 존재 | 반응 ID 대응 미확인, 조건으로 바로 채택하지 않음 |
| ASKCOS 로컬 상태 | service_unavailable, 연결 거부 | 조건 출력 없음 |
| tables/conditions_top3.csv | “(모델 실행 후 작성)” | 실제 조건 값 미입력 상태 |

출처: `results/ibuprofen/raw/parrot_raw.csv`, `results/ibuprofen/raw/askcos_local_run_status.json`, `results/ibuprofen/tables/conditions_top3.csv`.

---

## 6. 수율 예측 결과

6.1 수율 관련 도구는 RXN Yield와 DRFP 회귀가 있었다. 그러나 둘 다 이부프로펜 합성 수율로 보고할 수 있는 값을 주지 않았다.

6.2 RXN Yield는 `results/ibuprofen/raw/program_run_status.json`과 `results/ibuprofen/raw/program_status.json`에서 not_run으로 기록돼 있다. 추론 스크립트가 있다는 사실은 확인되지만, 실행 결과 파일은 없다. 따라서 RXN Yield 기반의 이부프로펜 수율 값은 없다.

6.3 DRFP 회귀 모델은 별도 로컬 환경에서 탐색됐고, `results/ibuprofen/raw/drfp_model_inventory.json`과 `results/ibuprofen/raw/drfp_yield_validation.json`에 자세히 기록돼 있다. 핵심 사실은 다음과 같다.

- 모델은 `C:\Users\DS\Desktop\drfp\models\buchwald-hartwig-xgb-model.json`에 존재하며, XGBoost JSON Booster 형식, 2048비트, 목적함수 `reg:squarederror`로 로딩됐다.
- 이 모델은 Buchwald-Hartwig 반응 영역용 체크포인트이며, 이번 프로젝트의 메틸 에스터화 반응 및 표준 이부프로펜이 아닌 입력 SMILES와는 반응 영역과 목표 구조 모두 맞지 않는다.
- 실제 추론 실행은 이부프로펜 수율로 적용되지 않는다는 전제 아래에서, 진단적 원시 추론값 `55.841209411621094`만 관찰됐다. 이 값은 `results/ibuprofen/summary.json`, `results/ibuprofen/tables/yields.csv`, `results/ibuprofen/raw/drfp_yield_validation.json`에 기록돼 있다.
- 이 값은 보고 수율로 쓰지 않는다. 적용 불가 사유는 “Buchwald-Hartwig 전용 체크포인트이며 입력 반응은 메틸 에스터화 반응이고, 프로젝트 입력 SMILES도 표준 이부프로펜과 다르다”로 정리돼 있다.

6.4 DRFP 지문 자체의 재현성 관련해서도 기록돼 있다. 현재 DRFP 0.3.7로 다시 인코딩한 결과, 원문 SMILES 기준 14비트, canonical SMILES 기준 24비트가 켜졌고, 과거 저장 벡터는 4비트였다. 즉, 과거 저장 지문과 현재 재계산 지문이 일치하지 않는다. 이 불일치 역시 `results/ibuprofen/raw/drfp_yield_validation.json`과 `results/ibuprofen/raw/drfp_model_inventory.json`에 기록돼 있다.

6.5 표 6은 수율 관련 상태를 정리한 것이다.

| 항목 | 상태 | 실제 값/사실 | 보고 수율 가능 여부 |
|---|---|---|---|
| RXN Yield | not_run | 결과 파일 없음 | 불가 |
| DRFP 회귀(원시 추론) | diagnostic_inference_only | 55.841209411621094 | 불가 |
| DRFP 회귀 적용성 | 적용 불가 | Buchwald-Hartwig 전용, 반응 영역/목표 구조 불일치 | 불가 |
| DRFP 지문 | 생성 완료(2048비트) | 원본 14 / canonical 24 nonzero; 과거 저장 4 | 지문 생성 자체가 수율은 아님 |
| 과거 지문 재현 | 재현되지 않음 | 4비트 vs 14/24비트 불일치 | 수치 임의 보정하지 않음 |

출처: `results/ibuprofen/raw/program_run_status.json`, `results/ibuprofen/raw/drfp_yield_validation.json`, `results/ibuprofen/raw/drfp_model_inventory.json`, `results/ibuprofen/summary.json`, `results/ibuprofen/tables/yields.csv`.

---

## 7. MOPAC PM7 및 3D 구조(보너스 실행)

7.1 이 항목은 프로젝트 기본 도구 실행과 별개로 보너스 폴더에서 독립 수행된 계산이다. 근거는 `results/ibuprofen/bonus/bonus_assessment_ko.md`, `results/ibuprofen/bonus/run_manifest.json`, `results/ibuprofen/bonus/ibuprofen_pm7.out`이다.  
7.2 보너스 계산에서는 표준 이부프로펜 중성 구조 SMILES `CC(C)Cc1ccc(C(C)C(=O)O)cc1`를 명시적으로 사용했다. 분자식은 C13H18O2, 평균 분자량은 약 206.28 g/mol로, 프로젝트 입력 SMILES와 다르다. 이 점은 2장과 7.1에서 이미 지적한 입력 구조 차이를 다시 보여준다.

7.3 MOPAC v23.2.5에서 PM7 PRECISE OPT GEO-OK 계산을 수행했고, 정상 종료됐다. 계산 시간은 약 1.99초다. 주요 계산값은 다음과 같다.

- 생성열: −104.24188 kcal/mol
- HOMO: −9.395 eV
- LUMO: +0.096 eV
- HOMO–LUMO 간격: 9.491 eV
- 이온화 퍼텐셜: 9.394673 eV
- 쌍극자 크기: 2.313 D
- 경험적 분자식: C13H18O2, 원자 33개, 분자량 206.2840

출처: `results/ibuprofen/bonus/ibuprofen_pm7.out`.

7.4 카복실기 산소의 계산 순전하는 MOPAC 출력 기준 원자 12 = −0.508362 e, 원자 13 = −0.559849 e로 기록돼 있다.  
7.5 이 값은 반경험적 계산 결과이며 실험 물성이나 반응 수율이 아니다. 생성열이나 궤도 에너지는 방법과 구조에 의존하므로, 실험값처럼 인용하지 않는다.  
7.6 초기 입력 경로 오류로 인한 MOPAC 오류 기록이 `results/ibuprofen/bonus/MOPAC_Error message.txt`에 남아 있으나, 이후 올바른 입력으로 재실행해 정상 출력이 생성됐다고 기록돼 있다.

7.7 3D 구조는 `results/ibuprofen/bonus/ibuprofen_3d.sdf`로 저장돼 있다. 이는 RDKit ETKDG/MMFF 기반 초기 conformer를 MOPAC 입력으로 쓰기 위해 만든 구조 파일이다. Discovery Studio Visualizer 2025에서 열어 화면 캡처나 주석을 남기는 작업은 이번 세션에서 수행되지 않았다. 따라서 3D 시각 자료는 현재 확보되지 않은 상태다.

7.8 표 7은 MOPAC PM7 계산 결과를 정리한 것이다.

| 속성 | 값 | 단위 | 비고 |
|---|---|---|---|
| 경험적 분자식 | C13H18O2 | - | 원자 33개 |
| 분자량 | 206.2840 | g/mol | 계산 출력 기준 |
| 생성열 | −104.24188 | kcal/mol | PM7, 기체상 모델 값 |
| HOMO | −9.395 | eV | 출력 기준 |
| LUMO | +0.096 | eV | 출력 기준 |
| HOMO–LUMO 간격 | 9.491 | eV | 출력 기준 |
| 이온화 퍼텐셜 | 9.394673 | eV | 출력 기준 |
| 쌍극자 크기 | 2.313 | D | SUM 기준 출력 |
| 계산 시간 | 약 1.99 | s | wall-clock |

출처: `results/ibuprofen/bonus/ibuprofen_pm7.out`, `results/ibuprofen/bonus/run_manifest.json`.

---

## 8. 문헌 기반 합성 경로(참고 정보)

8.1 이 절은 AI 예측 결과가 아니라 문헌에 보고된 합성 경로 정보를 정리한 것이다. 출처는 논문·특허·공개 저장소이며, 본문과 표의 수치는 문헌 보고값이다. 계산이나 실험 재현은 수행하지 않았다.  
8.2 프로젝트 입력 SMILES가 표준 이부프로펜과 다르므로, 아래 문헌 경로를 프로젝트 AI의 경로로 대체해서는 안 된다.

8.3 문헌 경로 A: Snead–Jamison 연속 흐름 합성.  
- 전체 공정은 이소부틸벤젠에서 시작하는 3개 결합 형성 단계로 보고돼 있다.  
- 논문은 각 단계 평균 수율이 90% 초과라고 요약하고, 전체 수율 83%를 보고한다.  
- 단계별 확인 가능한 개별 수치는 제한적이다. 1단계는 Beilstein review가 aryl ketone 수율 95%로 인용한 값이 확인되며, 2단계는 neat ICl, 체류 2.5분 조건에서 91%가 확인되지만 1분 조건의 개별 수율은 확인되지 않는다. 3단계 개별 수율은 검토한 자료에서 확인되지 않는다.  
- 따라서 누적 수율은 계산하지 않았고, 83%는 논문이 직접 보고한 전체값으로만 인용한다.

8.4 표 8은 문헌 경로 A의 확인된 값을 정리한 것이다.

| 단계 | 반응물 → 생성물 | 확인된 문헌값 | 단위 | 출처/해석 |
|---|---|---|---|---|
| 1 | Isobutylbenzene + propionyl chloride → 1-(4-isobutylphenyl)propan-1-one | 95 | % | Beilstein review가 membrane separator 출구 수율로 보고; 원 논문은 평균 단계 수율 >90% 요약 |
| 2 | Aryl ketone → methyl 2-(4-isobutylphenyl)propanoate | 91 | % | ICl neat, 체류 2.5분 조건; 1분 조건 개별값 미확인 |
| 3 | Methyl ibuprofen ester → ibuprofen(나트륨 염 형태 포함 가능) | 미확인 | - | 단계별 단독 수율 미확인 |
| 전체 | Isobutylbenzene → 최종 ibuprofen 계열 산물 | 83 | % | 논문 직접 보고 전체값, 단계 수율 곱이 아님 |

출처: Snead & Jamison, Angew. Chem. Int. Ed. 2015, 54, 983–987; Beilstein J. Org. Chem. 2017, 13, 962–987.

8.5 문헌 경로 B: BHC 특허 경로.  
- 이 특허는 isobutylbenzene → 4-isobutylacetophenone → 1-(4-isobutylphenyl)ethanol → ibuprofen의 3단계를 다룬다.  
- 보고된 값은 주로 GC/GLC 전환율과 선택도이며, 단리 수율은 확인되지 않는다.  
- 따라서 전환율이나 선택도를 수율처럼 바꾸어 쓰거나, 곱해서 전체 수율로 만들지 않는다.

8.6 표 9는 문헌 경로 B의 보고된 분석값을 정리한 것이다.

| 단계 | 반응물 → 생성물 | 조건(요약) | 보고된 값 | 해석 |
|---|---|---|---|---|
| 1 | Isobutylbenzene + acetic anhydride → 4-isobutylacetophenone | 무수 HF, 80 °C, 3 h | GLC 전환율 85%; IBAP 선택도 81% | 전환율·선택도, 단리 수율 아님 |
| 2 | 4-isobutylacetophenone + H2 → 1-(4-isobutylphenyl)ethanol | MeOH, 5% Pd/C, 30 °C, H2 100 psig, 1 h | GC 전환율 99.5%; IBPE 선택도 96.6% | 전환율·선택도, 단리 수율 아님 |
| 3 | 1-(4-isobutylphenyl)ethanol + CO + H2O → ibuprofen | Pd/phosphine 촉매, 산성 수성 매질/할라이드 | Example 6: IBPE 전환율 99%; ibuprofen 선택도 69% | 전환율·선택도, 단리 수율 아님 |

출처: US Patent 4,981,995 A, Examples 1, 2, 6.

8.7 문헌 출처는 다음과 같다.  
- Snead, D. R.; Jamison, T. F. Angew. Chem. Int. Ed. 2015, 54, 983–987. DOI: 10.1002/anie.201409093  
- Beilstein J. Org. Chem. 2017, 13, 962–987  
- US Patent 4,981,995 A, Elango et al.  
- RXN Yield 저장소 README: https://github.com/rxn4chemistry/rxn_yields  
- PubChem Ibuprofen CID 3672: https://pubchem.ncbi.nlm.nih.gov/compound/3672

문헌 수율 관련 보조 파일은 `results/ibuprofen/bonus/yield/literature_yields.csv`, `results/ibuprofen/bonus/yield/yield_evidence.json`, `results/ibuprofen/bonus/yield/yield_review_ko.md`이다.

---

## 9. EPI Suite 물성 예측(보너스 실행)

9.1 EPI Suite MPBPWIN 예측은 별도 보너스 작업으로 수행됐다. 근거는 `results/ibuprofen/bonus/episuite/mpbpwin_response.json`, `results/ibuprofen/bonus/episuite/run_record.json`, `results/ibuprofen/bonus/episuite/episuite_result_ko.md`이다.  
9.2 입력은 표준 이부프로펜 SMILES `CC(C)Cc1ccc(C(C)C(=O)O)cc1`이며, 분자식 C13H18O2, 분자량 206.287 g/mol로 표시된다.

9.3 예측값은 다음과 같다.  
- 끓는점: 323.1120910644531 °C  
- 녹는점(selected): 94.21884155273438 °C  
- 녹는점(adapted Joback): 132.64999389648438 °C  
- 녹는점(Gold/Ogle): 75.00326538085938 °C

9.4 이 값들은 모델 예측치다. 응답의 experimentalValues는 비어 있고, 화면도 실험값을 “Not available”로 표시한다. 따라서 실험값으로 해석하지 않는다.  
9.5 계산은 EPA 공식 안내가 가리키는 공개 웹 베타에서 수행했고, 로그인·유료 라이선스·유료 API 비용은 요구되지 않았다.  
9.6 이 결과는 요청에 따라 기본 보고서에 반영하지 않고 보너스 폴더에만 저장했다.

출처: `results/ibuprofen/bonus/episuite/mpbpwin_response.json`, `results/ibuprofen/bonus/episuite/run_record.json`.

---

## 10. 하네스 비교 준비 상태(보너스 점검)

10.1 OpenCode와 Pi의 동일 프롬프트 비교는 현재 보류 상태다. 근거는 `results/ibuprofen/bonus/harness_comparison/status_ko.md`와 `results/ibuprofen/bonus/harness_comparison/run_status.json`이다.  
10.2 확인 결과, OpenCode CLI는 `C:\Users\DS\AppData\Roaming\npm\opencode.cmd`에서 확인되며 버전은 2.3.0이다. Pi CLI는 확인한 로컬 설치 영역에서 발견되지 않았다.  
10.3 동일 테스트 프롬프트는 실행하지 않았고, 모델/API 호출도 수행하지 않았다. 따라서 우열 판단이나 비교 수치는 없다.  
10.4 이 비교는 Pi CLI가 설치된 뒤 같은 입력·모델·도구 권한·시간 제한으로 같은 프롬프트를 실행해야 의미를 갖는다. 지금은 그 전 단계인 상태 확인만 이뤄졌다.

출처: `results/ibuprofen/bonus/harness_comparison/status_ko.md`, `results/ibuprofen/bonus/harness_comparison/run_status.json`.

---

## 11. 파일·증거 경로 지도

11.1 아래 표는 보고서 각 부분에서 사용한 주요 증거 파일의 실제 경로다. 숫자는 앞선 절 번호다.

| 절 | 증거 파일 | 실제 경로 |
|---|---|---|
| 2 | 입력 정의 | `results/ibuprofen/input.json` |
| 2 | SMILES 검증·분자 특성 | `results/ibuprofen/smiles_validation.json` |
| 2 | 분석 준비 상태 | `results/ibuprofen/analysis_prep_report.json` |
| 2 | 요약 상태 | `results/ibuprofen/summary.json` |
| 3 | 실행 상태 | `results/ibuprofen/raw/program_run_status.json`, `results/ibuprofen/raw/program_status.json` |
| 3 | AiZynthFinder 요약 | `results/ibuprofen/raw/aizynth_summary.json` |
| 3 | ASKCOS 로컬 상태 | `results/ibuprofen/raw/askcos_local_run_status.json` |
| 3 | API 일시 중단 상태 | `results/ibuprofen/api_interrupt_status.json`, `results/ibuprofen/api_status.json` |
| 4 | 경로 반응 목록 | `results/ibuprofen/raw/route_reactions.json` |
| 4 | SynthEx 원시 출력 | `results/ibuprofen/raw/synthex_raw.json` |
| 5 | Parrot 원시 출력 | `results/ibuprofen/raw/parrot_raw.csv` |
| 5 | 조건 표 틀 | `results/ibuprofen/tables/conditions_top3.csv` |
| 6 | DRFP 수율 검증 | `results/ibuprofen/raw/drfp_yield_validation.json` |
| 6 | DRFP 모델 탐색 | `results/ibuprofen/raw/drfp_model_inventory.json` |
| 6 | DRFP 지문 | `results/ibuprofen/raw/drfp_fingerprints.json` |
| 6 | 수율 요약 | `results/ibuprofen/summary.json`, `results/ibuprofen/tables/yields.csv` |
| 7 | MOPAC 출력 | `results/ibuprofen/bonus/ibuprofen_pm7.out` |
| 7 | 3D 구조 | `results/ibuprofen/bonus/ibuprofen_3d.sdf` |
| 7 | 보너스 평가 | `results/ibuprofen/bonus/bonus_assessment_ko.md`, `results/ibuprofen/bonus/run_manifest.json` |
| 7 | 초기 MOPAC 오류 기록 | `results/ibuprofen/bonus/MOPAC_Error message.txt` |
| 8 | 문헌 수율 표 | `results/ibuprofen/bonus/yield/literature_yields.csv` |
| 8 | 문헌 증거 | `results/ibuprofen/bonus/yield/yield_evidence.json`, `results/ibuprofen/bonus/yield/yield_review_ko.md` |
| 9 | EPI Suite 결과 | `results/ibuprofen/bonus/episuite/mpbpwin_response.json`, `results/ibuprofen/bonus/episuite/run_record.json`, `results/ibuprofen/bonus/episuite/episuite_result_ko.md` |
| 10 | 하네스 비교 상태 | `results/ibuprofen/bonus/harness_comparison/status_ko.md`, `results/ibuprofen/bonus/harness_comparison/run_status.json` |

---

## 12. 한계와 주의사항

12.1 입력 구조 문제다. 프로젝트 입력 SMILES는 이름이 이부프로펜이더라도 표준 이부프로펜과 다르다. 따라서 이번 프로젝트의 AI 경로·반응·조건 출력을 표준 이부프로펜에 대한 결과로 해석하면 안 된다.  
12.2 경로 해결 실패다. AiZynthFinder는 258개 경로를 생성했지만 해결 경로는 0개다. 완결 합성 경로를 확보했다는 증거는 없다.  
12.3 SynthEx 출력은 오프라인 데모 범위의 1단계 분해 제안이며, `solved`는 false다. 이를 완결 경로로 제시해서는 안 된다.  
12.4 조건 출력이 불완전하다. Parrot top-15 출력은 존재하지만 다수 반응 ID에 대한 행이 없다고 기록됐고, ASKCOS는 실행되지 않았다. 따라서 이부프로펜 합성에 대응하는 검증된 조건 표를 만들 수 없다.  
12.5 수율 출력이 없다. RXN Yield는 미실행이고, DRFP 회귀는 Buchwald-Hartwig 영역 전용이라 이번 반응과 목표 구조에 적용되지 않는다. 진단 추론값은 수율 보고값으로 쓰지 않는다.  
12.6 DRFP 지문 재현성 문제다. 과거 저장 지문과 현재 DRFP 0.3.7 재계산 지문이 일치하지 않는다. 이 불일치는 임의로 보정하지 않는다.  
12.7 MOPAC과 EPI Suite 결과는 계산 예측값과 모델 예측값이다. 실험 물성·수율이 아니며, 기본 보고서의 핵심 실험 근거로 대체하지 않는다.  
12.8 하네스 비교는 미실행이다. OpenCode와 Pi의 실제 비교 결과는 없다.  
12.9 이 보고서는 모델의 일반 성능을 평가하지 않는다. 홀드아웃 검증 자료가 없기 때문이다.

---

## 13. 결론

이번 실행 상태에서 확인할 수 있는 사실은, 입력 SMILES가 표준 이부프로펜과 다르고, 경로 도구들 중 완제품 합성 경로를 해결한 사례는 없으며, 조건·수율 도구는 차단·미실행·적용 불가 상태였다는 점이다. 따라서 현재 저장 결과만으로 이부프로펜 합성을 완결했다고 말할 수 없다. 문헌상의 합성 경로는 참고 정보로 정리할 수 있고, MOPAC이나 EPI Suite 같은 보너스 계산도 존재하지만, 이들은 계산 예측값과 모델 예측값으로서 실험 수율이나 실험 물성과는 구분된다. 보고서는 확인된 출력만 옮기고, 비어 있거나 적용 불가한 값은 임의로 채우지 않았다.
