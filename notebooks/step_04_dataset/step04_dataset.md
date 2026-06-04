# STEP 4. 학습 데이터셋 구성

## 목표

STEP 3에서 만든 전처리 결과물을 기반으로 모델 학습에 사용할 train/val Dataset을 구성한다.
결과물은 `src/dataset.py`에 저장한다.

---

## 입력 파일

| 파일 | 설명 |
|------|------|
| `output/train_preprocessed.csv` | train_audio 전처리 결과 |
| `output/labels_preprocessed.csv` | soundscapes labeled 전처리 결과 (739개 구간) |

---

## 출력 파일

| 파일 | 설명 |
|------|------|
| `output/train_audio_train.csv` | train_audio 학습 split |
| `output/train_audio_val.csv` | train_audio 검증 split |

---

## 데이터셋 구성 전략

### 학습 데이터 ① — train_audio

- train_preprocessed.csv 기반
- 파일 단위 stratified split (1행 = 1파일) — `primary_label` 기준 80/20
- **rare 종 처리**: 샘플 수 ≤ 5인 종은 val에 넣지 않고 전부 train으로 강제 배정
- 결과: `train_audio_train.csv`, `train_audio_val.csv`

### 학습 데이터 ② — soundscapes labeled

- `output/labels_preprocessed.csv` 직접 사용 (별도 복사 없음)
- 739개 구간 전체를 train에만 포함 (val 미사용)
- 이유: 739개는 사이트 단위 분할 시 val이 너무 적어짐

### val 구성

- train_audio val split만 사용
- soundscapes는 val에 포함하지 않음

---

## 처리 순서

### 1. rare 종 분리

- `train_preprocessed.csv`에서 `primary_label` 기준 종별 샘플 수 집계
- 샘플 수 ≤ 5인 종 목록을 추출하여 `rare_df`로 분리
- 나머지를 `normal_df`로 분리

### 2. normal_df stratified split

- 파일 단위(1행 = 1파일) `primary_label` 기준 `train_test_split(stratify=primary_label)` 사용
- 비율: train 80% / val 20%
- `random_state` 고정 (재현성 보장)

### 3. rare 종 train 합치기

- `rare_df`를 train split에 concat
- val에는 rare 종(샘플 수 ≤ 5)이 없어야 함

### 4. 저장

- `train_audio_train.csv`, `train_audio_val.csv` 저장

### 5. PyTorch Dataset 클래스 정의 (`src/dataset.py`)

두 소스 각각에 대한 `torch.utils.data.Dataset` 클래스를 작성한다.

**TrainAudioDataset**
- `train_audio_train.csv` 또는 `train_audio_val.csv` 로드
- `__getitem__`: filepath(문자열), multi_hot_vector(JSON → list) 반환
- 오디오 로드 / 멜 스펙트로그램 변환 / tensor 변환은 STEP 5에서 추가

**SoundscapesDataset**
- `output/labels_preprocessed.csv` 로드
- `__getitem__`: filepath(문자열), start_sec/end_sec(초 단위 int), multi_hot_vector(JSON → list) 반환
- start/end는 시간 문자열(00:00:00)이므로 초 단위로 변환 필요 (`h*3600 + m*60 + s`)
- 오디오 로드 / 멜 스펙트로그램 변환 / tensor 변환은 STEP 5에서 추가

---

## 최종 컬럼 구조

### train_audio_train.csv / train_audio_val.csv

train_preprocessed.csv와 동일한 컬럼 구조 유지

| 컬럼 | 설명 |
|------|------|
| `filepath` | 오디오 파일 상대 경로 |
| `primary_label` | 주 종 코드 |
| `secondary_labels` | 파싱된 종 코드 리스트 |
| `multi_hot_vector` | 길이 234짜리 JSON 문자열 |
| `collection` | XC 또는 iNat |
| `rating` | 음질 평점 |
| `duration_sec` | 오디오 길이 (초) |

---

## 검증 체크리스트

| 체크 | 항목 |
|------|------|
| ☐ | train + val 합계가 원본 train_preprocessed.csv 행 수와 일치하는지 확인 |
| ☐ | val에 rare 종(샘플 수 ≤ 5)이 없는지 확인 |
| ☐ | train/val primary_label 분포가 stratified 됐는지 확인 (파일 단위) |
| ☐ | labels_preprocessed.csv 행 수가 739개인지 확인 |
| ☐ | train_preprocessed.csv 기준 primary_label 종 수가 206개임을 확인 (taxonomy 234종 중 28종은 train_audio 미존재) |
| ☐ | Dataset __getitem__ 반환값 확인 (filepath 문자열, multi_hot_vector list 길이 234) |

---

## 발표용 시각화 (노트북에서 실행)

### 1. train/val 샘플 수 비교 막대차트

- X축: train / val
- Y축: 샘플 수
- train_audio 기준
- 저장 경로: `output/figures/step04_train_val_split.png`

### 2. rare 종 분포 막대차트

- 샘플 수 ≤ 5인 종 목록과 각 샘플 수 시각화
- 몇 개 종이 rare에 해당하는지 확인용
- 저장 경로: `output/figures/step04_rare_species.png`

### 3. train/val primary_label 분포 비교 히스토그램

- train과 val의 종별 샘플 수 분포를 겹쳐서 표시
- stratified split이 잘 됐는지 확인용
- 저장 경로: `output/figures/step04_label_distribution.png`

### 4. 데이터 소스별 최종 학습 구성 파이차트

- train_audio_train / labels_preprocessed(soundscapes) 샘플 수 비율
- 전체 학습 데이터에서 각 소스가 차지하는 비중 확인용
- 저장 경로: `output/figures/step04_source_ratio.png`

---

## 주의사항

- `train_test_split`은 `random_state` 고정 필수 — 재현성 보장
- rare 종을 val에서 제외하면 val ROC-AUC에서 해당 종은 평가되지 않음 — 정상
- taxonomy 234종 중 train_preprocessed.csv에 206종 존재, 나머지 28종은 train_audio 미존재 — multi_hot_vector는 234 고정이므로 코드 문제 없음
- STEP 5/6에서 `TrainAudioDataset`과 `SoundscapesDataset`을 합칠 때 `torch.utils.data.ConcatDataset` 사용
- soundscapes `start`/`end`는 `00:00:00` 형식 → 초 단위 변환: `h*3600 + m*60 + s` (Dataset 내부에서 처리)
- `secondary_labels`, `species_list` 컬럼은 CSV 로드 시 `ast.literal_eval()` 필요
- `multi_hot_vector` 컬럼은 CSV 로드 시 `json.loads()` 필요
