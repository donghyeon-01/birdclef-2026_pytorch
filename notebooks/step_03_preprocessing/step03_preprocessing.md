# STEP 3. 전처리 (Preprocessing)

## 목표

EDA에서 발견한 문제들을 실제로 처리한다.
결과물은 `src/preprocessing.py`에 저장한다.

---

## 입력 파일

| 파일 | 설명 |
|------|------|
| `data/taxonomy.csv` | 234종 클래스 정의 |
| `data/train.csv` | 35,549개 학습 오디오 메타데이터 |
| `data/train_soundscapes_labels.csv` | 현장녹음 전문가 주석 (원본 1,478행) |
| `data/train_soundscapes/` | 10,658개 현장녹음 파일 |
| `notebooks/artifacts/train_audio_metadata.csv` | 오디오 파일별 duration_sec 메타데이터 |

---

## 출력 파일

| 파일 | 설명 |
|------|------|
| `output/train_preprocessed.csv` | train.csv 전처리 결과 |
| `output/labels_preprocessed.csv` | labels.csv 전처리 결과 |
| `output/unlabeled_files.csv` | pseudo-label 대상 파일 목록 |

---

## 처리 순서

### 1. species2idx 로드

`src/species_map.py`의 `build_species_map()`을 호출하여 `species2idx`와 `idx2species`를 가져온다.

---

### 2. train.csv 전처리

**2-1. collection 분리**
- `collection` 컬럼 기준으로 XC와 iNat을 분리한다.

**2-2. XC rating 필터링**
- XC 데이터에서 `rating`이 3.0 미만인 행을 제거한다.
- iNat은 rating이 전부 0이므로 필터링 없이 전체 유지한다.

**2-3. secondary_labels 파싱**
- `secondary_labels` 컬럼은 문자열 형태의 리스트이다.
- `ast.literal_eval()`을 사용해 실제 파이썬 리스트로 변환한다.
- 값이 없거나 빈 리스트인 경우 빈 리스트 `[]`로 처리한다.

**2-4. multi-hot vector 생성**
- `primary_label`과 `secondary_labels`를 합쳐서 길이 234짜리 multi-hot vector를 생성한다.
- `species2idx`를 사용하며, taxonomy에 없는 종은 무시한다.

**2-5. duration_sec 컬럼 join**
- `notebooks/artifacts/train_audio_metadata.csv`를 `filename` 기준으로 join한다.
- `duration_sec` 컬럼을 메타데이터로 보존한다. (실제 zero-padding은 STEP 5에서 수행)

**2-6. filepath 컬럼 생성**
- `data/train_audio/` + `filename` 컬럼을 합쳐 상대 경로로 `filepath` 컬럼을 생성한다.
- STEP 4에서 파일을 읽을 때 사용한다.

**2-7. collection 컬럼 유지**
- XC/iNat 출처 정보를 분석 및 디버깅에 활용하기 위해 `collection` 컬럼을 유지한다.

**2-8. XC + iNat 재통합**
- 처리된 XC와 iNat을 다시 합쳐 `train_preprocessed.csv`로 저장한다.

---

### 3. labels.csv 전처리

**3-1. 중복 제거**
- `filename`, `start`, `end`, `primary_label` 기준으로 중복 제거한다.
- 1,478행 → 739행이 되어야 한다.

**3-2. primary_label 파싱**
- `primary_label` 컬럼은 `;`로 구분된 멀티라벨 문자열이다.
- `;` 기준으로 split하여 종 코드 리스트로 변환한다.

**3-3. multi-hot vector 생성**
- 파싱된 종 코드 리스트를 `species2idx`로 변환하여 길이 234짜리 multi-hot vector를 생성한다.

**3-4. filepath 컬럼 생성**
- `data/train_soundscapes/` + `filename` 컬럼을 합쳐 `filepath` 컬럼을 생성한다.

**3-5. 저장**
- 결과를 `labels_preprocessed.csv`로 저장한다.

---

### 4. unlabeled 파일 목록 생성

- `data/train_soundscapes/` 전체 파일 목록을 읽는다.
- labels.csv에 등장하는 66개 파일을 제외한다.
- 나머지 10,592개가 pseudo-label 대상이다.
- `filepath` 컬럼만 가진 DataFrame으로 `unlabeled_files.csv`에 저장한다.

---

## 최종 컬럼 구조

### train_preprocessed.csv

| 컬럼 | 설명 |
|------|------|
| `filepath` | `data/train_audio/` 기준 상대 경로 |
| `primary_label` | 주 종 코드 |
| `secondary_labels` | 파싱된 종 코드 리스트 |
| `multi_hot_vector` | 길이 234짜리 JSON 문자열 |
| `collection` | XC 또는 iNat |
| `rating` | 음질 평점 (iNat은 0) |
| `duration_sec` | 오디오 길이 (초) |

### labels_preprocessed.csv

| 컬럼 | 설명 |
|------|------|
| `filepath` | `data/train_soundscapes/` 기준 상대 경로 |
| `start` | 구간 시작 시간 |
| `end` | 구간 종료 시간 |
| `species_list` | 파싱된 종 코드 리스트 |
| `multi_hot_vector` | 길이 234짜리 JSON 문자열 |

---

## 검증 체크리스트

| 체크 | 항목 |
|------|------|
| ☐ | iNat 전체 유지, XC rating<3.0 제거 확인 |
| ☐ | secondary_labels가 리스트 타입으로 변환됐는지 확인 |
| ☐ | labels.csv 중복 제거 후 739행인지 확인 |
| ☐ | multi-hot vector 길이가 234인지 확인 |
| ☐ | filepath 컬럼이 실제 파일 경로와 일치하는지 샘플 확인 |
| ☐ | unlabeled_files.csv 파일 수 10,592개인지 확인 |

---

## 발표용 시각화 (노트북에서 실행)

### 1. XC rating 필터링 전후 비교 막대차트

- X축: rating 구간 (1.0, 2.0, 3.0, 4.0, 5.0)
- Y축: 파일 수
- 필터링 기준선(rating=3.0)을 수직선으로 표시
- 제거된 구간과 유지된 구간을 다른 색으로 구분
- 저장 경로: `output/figures/step03_rating_filter.png`

### 2. label 밀도 분포 히스토그램

- 각 샘플의 multi-hot vector에서 1의 개수 (= 해당 샘플에 등장하는 종 수) 분포
- 단일 종 vs 멀티 종 비율 확인용
- 저장 경로: `output/figures/step03_label_density.png`

### 3. 클래스별 샘플 수 상위 20종 막대차트

- multi-hot vector 기준으로 각 종(클래스)에 샘플이 몇 개 할당됐는지 집계
- 상위 20종만 표시, 클래스 불균형 심각도 시각화
- 저장 경로: `output/figures/step03_class_imbalance.png`

---

## 주의사항

- iNat `rating=0`은 저품질이 아니라 iNat 정책상 0이므로 제거하면 안 됨
- `species2idx`에 없는 종 코드가 secondary_labels에 등장할 수 있음 → 무시 처리
- multi-hot vector는 numpy array가 아닌 JSON 문자열로 CSV에 저장, 로드 시 역변환 필요
- train_soundscapes의 labels.csv 기준 데이터는 5초 구간 단위임 (파일 단위 아님)
- zero-padding 실제 처리는 STEP 5에서 수행, 여기서는 duration_sec 보존만 함
