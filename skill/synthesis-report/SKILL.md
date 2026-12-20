---
name: synthesis-report-ibuprofen
description: 이부프로펜 합성 경로·조건·수율 모델 실행 결과를 근거로 한국어 보고서를 작성하고, 입력 구조 및 실행 상태를 검증한다.
---

# 이부프로펜 합성 보고서 스킬

## 작업 폴더와 기준 자료

- 실행 결과: `results/ibuprofen/`
- 보고서: `report/report.md`, `report/report.docx`, `report/figures/`
- Solar Pro 4 재생성 프롬프트: `skill/synthesis-report/SOLAR_PRO4_PROMPT.md`
- 참고 보고서 형식: `C:\Users\DS\organic-synthesis-project-public\report`

## 필수 절차

1. `results/ibuprofen/input.json`의 이름과 SMILES를 대조한다. RDKit으로 canonical SMILES, 분자식, 분자량을 계산하고 기준 이부프로펜 구조 `CC(C)Cc1ccc(cc1)[C@@H](C)C(=O)O`와 확인한다. 불일치하면 보고서에 먼저 알리고 해당 실행 결과를 이부프로펜 결과로 오인하지 않는다.
2. `raw/program_run_status.json`, `raw/program_status.json`, 모델별 원시 산출물, 로컬 API 상태 로그를 확인한다. 경로 개수, 해결 개수, demo/offline 범위, HTTP 오류, 출력 부재를 구분한다.
3. 조건·수율 표와 원시 파일의 실제 값만 옮긴다. placeholder, 누락 또는 오류는 임의로 채우지 않는다. DRFP fingerprint와 수율 회귀는 별개 기능으로 취급한다.
4. `SOLAR_PRO4_PROMPT.md`의 제목·목차·장 구성과 근거 규칙으로 `report/report.md`를 작성한다. 표지 제목, 목차, 본문 장·절을 참고 보고서 형식과 맞춘다.
5. 구조 비교나 검증된 경로 그림을 `report/figures/`에 저장하고 본문에 Markdown 상대경로로 넣는다. 미해결 경로나 표적 불일치가 있으면 이를 완결 합성 경로처럼 그리지 않는다.
6. DOCX를 생성한다. 문체를 손볼 때 본문을 직접 수정하지 않고 프롬프트를 고쳐 전체 보고서를 다시 생성한다.
7. Solar Pro 4 호출 기록이 없으면 Solar Pro 4가 작성했다고 쓰지 않는다. 프롬프트 준비 여부와 실제 생성 실행을 구분한다.

## 현재 프로젝트에서 발견된 입력 주의사항

현재 `results/ibuprofen/input.json`은 이름을 이부프로펜으로 지정했지만 SMILES는 `CC(C)Cc1ccccc1C(C)C(O)C(=O)O`이며 분자식 C14H20O3, 분자량 약 236.31 g/mol이다. 기준 이부프로펜은 C13H18O2, 약 206.28 g/mol이다. 따라서 입력 SMILES를 먼저 교정한 뒤 모델을 재실행하기 전까지 실행 결과를 이부프로펜 성능으로 해석하지 않는다.

현재 저장된 실행 상태의 핵심 사실: AiZynthFinder 258개 경로/0개 해결(해당 입력 구조); SynthEx 오프라인 데모; ASKCOS 원격 429 및 localhost:9100 연결 거부; Parrot top-15 출력은 경로와 연결 확인되지 않음; RXN Yield 미실행. 추가 읽기 전용 검색에서 `C:\Users\DS\Desktop\drfp\models\buchwald-hartwig-xgb-model.json` 회귀 모델을 찾았고 별도 임시 venv에서 2048-bit 지문과 로드를 검증했다. 시험 반응은 Buchwald–Hartwig 범위가 아니므로 원시 출력은 수율 적용 불가다. 과거 저장 지문과 새 인코딩 사이 불일치도 기록돼 있다. MOPAC 표는 placeholder다. 보고서 작성 시 이 문단보다 최신 상태 파일과 원시 결과를 우선한다.

## 도구 역할 및 해석

| 역할 | 도구 | 출력 해석 |
|---|---|---|
| 합성 경로 | AiZynthFinder, SynthEx | 후보 분해·경로이며 재고 완결 여부와 실행 범위를 함께 표시 |
| 합성 조건 | ASKCOS, Parrot | 해당 경로의 반응 SMILES와 대응을 확인한 조건 후보만 보고 |
| 수율 | RXN Yield, DRFP 회귀 | 학습 범위와 적용 가능성이 뒷받침될 때만 예측 수율로 기재 |
| 반응 표현 | DRFP | 지문 생성 자체는 수율 예측이 아님 |

점수·정책확률·순위는 성공확률이나 실험 수득률로 해석하지 않는다. 홀드아웃 검증 자료가 없으면 모델의 일반 성능을 평가하지 않는다.
