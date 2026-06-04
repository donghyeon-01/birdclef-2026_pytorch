# BirdCLEF 2026 프로젝트 진행상황

## 프로젝트 개요

- **대회**: Kaggle BirdCLEF+ 2026
- **목표**: 브라질 판타날 습지 현장 녹음에서 234종 자동 식별
- **평가지표**: 클래스별 ROC-AUC
- **팀 구성**: 동현(donghyeon-01) + 팀원(minugii)
- **GitHub**: https://github.com/donghyeon-01/birdclef-2026

---

## 기술 스택

- **언어**: Python 3.11
- **라이브러리**: PyTorch, librosa, numpy, pandas, matplotlib, seaborn, scikit-learn, timm
- **환경**: VSCode + Jupyter Notebook
- **가상환경**: conda `birdclef` 환경
- **활성화**: `conda activate birdclef`

---

## 확정된 파이프라인

```
STEP 0. 원본 파일
  taxonomy.csv / train.csv / train_audio/ / train_soundscapes/ + labels.csv
  test_soundscapes/ / sample_submission.csv

STEP 1. taxonomy → species2idx ✅ 완료
  taxonomy 234종 전체 기준으로 딕셔너리 생성
  (train에 없는 28종도 포함)

STEP 2. EDA ✅ 완료
  taxonomy_eda / train_csv_eda / train_audio_eda
  train_soundscapes_eda / train_soundscapes_labels_eda

STEP 3. EDA 근거로 전처리 ✅ 완료
  train.csv 전처리 + labels.csv 전처리
  → output/train_preprocessed.csv
  → output/labels_preprocessed.csv
  → output/unlabeled_files.csv

STEP 4. 학습 데이터셋 구성 ✅ 완료
  학습 데이터 ① : train_audio_train.csv (stratified split 80%)
  학습 데이터 ② : labels_preprocessed.csv 전체 (soundscapes, val 미사용)
  val : train_audio_val.csv (stratified split 20%, rare 종 ≤5 제외)
  PyTorch Dataset 클래스 정의 (TrainAudioDataset / SoundscapesDataset)

STEP 5. 전처리 (오디오 → 이미지) ← 현재 진행 중
  librosa → 멜 스펙트로그램 변환 (128×313)
  NumPy 0~1 정규화
  5초 슬라이딩 윈도우 청크 분할 (iNat 짧은 파일 → zero-padding)
  5초 구간 선택 전략: 중간 5초 기준, rare 종은 랜덤
  오디오 노이즈 제거 (Silero-VAD, human speech 제거)
  torch.utils.data.DataLoader 구성

STEP 6. 1차 학습 (PyTorch ResNet50)
  timm 라이브러리 ResNet50 백본
  멀티라벨 분류: BinaryCrossentropy + Adam
  ConcatDataset(TrainAudioDataset + SoundscapesDataset) → DataLoader
  val ROC-AUC 기준 best_model.pth 저장
  결과 보고 후 EfficientNet-B0으로 업그레이드 예정

STEP 7. Pseudo-label 생성
  라벨 없는 soundscape 구간 (unlabeled_files.csv, 10,592개 파일)
  best_model.pth로 예측 → 확률 높은 구간만 임시 라벨

STEP 8. 2차 학습
  기존 데이터 + pseudo-label → 최종 모델 완성

STEP 9. 예측 및 제출
  test_soundscapes/ → 5초 분할 → 234종 확률
  sample_submission.csv 형식 맞춰 submission.csv 제출
```

---

## 모델 구조 (확정)

```
입력: 멜 스펙트로그램 (1채널, 128×313)
  ↓
ResNet50 백본 (timm, pretrained=True)
  ↓
Global Average Pooling
  ↓
FC Layer → Dense(234) + Sigmoid
  ↓
출력: 234종 각각 확률값 (멀티라벨 분류)

손실함수: BinaryCrossentropy (BCE)
옵티마이저: Adam
```

> 1차 학습: ResNet50 베이스라인
> 결과 확인 후 EfficientNet-B0(timm)으로 업그레이드 예정

---

## 데이터 구조

### 파일 목록
```
data/
├── taxonomy.csv              # 234종 클래스 목록
├── train.csv                 # 35,549개 학습 메타데이터
├── sample_submission.csv     # 제출 형식
├── train_audio/              # 종별 폴더 / *.ogg
├── train_soundscapes/        # 10,658개 현장 녹음 *.ogg
│   └── labels.csv            # 66개 파일 전문가 주석
└── test_soundscapes/         # 예측 대상 (채점용)
```

### train.csv 주요 컬럼
```
primary_label    : 종 코드 (eBird 또는 iNat taxon ID)
secondary_labels : 함께 녹음된 다른 종 목록 (문자열 list)
rating           : 음질 평점 1~5 (iNat은 0)
collection       : XC 또는 iNat
filename         : 오디오 파일 경로
```

### labels.csv 구조
```
filename      : train_soundscapes/ 안의 파일명
start / end   : 5초 구간 시간 (00:00:00 형식)
primary_label : 종 ID들 (';' 로 구분된 멀티라벨)
```

---

## 전처리 결과 (STEP 3 완료)

### train_preprocessed.csv 주요 내용
- XC rating < 3.0 제거 후 최종 통합
- iNat rating=0 전체 유지 (iNat 정책상 0, 저품질 아님)
- secondary_labels 파싱 완료 (ast.literal_eval)
- multi_hot_vector 생성 완료 (길이 234, JSON 문자열)
- filepath / collection / rating / duration_sec 컬럼 포함
- train에 존재하는 종: 206종 (taxonomy 234종 중 28종 미존재 — 정상)

### labels_preprocessed.csv 주요 내용
- 중복 제거 완료: 1,478행 → 739행
- primary_label ';' 파싱 완료
- multi_hot_vector 생성 완료
- 멀티 종 구간 89.4% → BCE Loss + Sigmoid 전략 확정

### unlabeled_files.csv
- pseudo-label 대상 10,592개 파일 목록

---

## 데이터셋 구성 전략 (STEP 4)

```
train_audio
  → rare 종(파일 수 ≤ 5) 전부 train 강제 배정
  → 나머지 primary_label 기준 stratified split (80/20)
  → train_audio_train.csv / train_audio_val.csv

soundscapes labeled (labels_preprocessed.csv)
  → 739개 전체 train only (val 미사용)
  → 이유: 사이트 단위 분할 시 val이 너무 적어짐

val
  → train_audio val split만 사용
```

---

## EDA 완료 현황

### ✅ train_soundscapes_labels EDA 완료

**결과 요약**
- 전체 1478개 구간 (중복 포함) → 실제 고유 구간 739개
- 66개 파일 전부 중복 상태 (labels.csv 전체가 두 번 concat된 것으로 추정)
- 멀티 종 구간 89.4% → BCE Loss + Sigmoid 전략 확정
- 클래스 불균형 심각 (333배 차이) → 가중치 부여 필요
- taxonomy 매칭 100% → species2idx 생성 안전

### ✅ train_soundscapes EDA 완료

**결과 요약**
- 전체 파일: 10,658개 (모두 60초, 파일당 12개 5초 청크 가능)
- 고유 사이트: 23개 (S01~S23)
- S22 압도적 (3,383개), S01/S02 각 2000개 이상, 나머지 대부분 100개 미만
- 계절 편향: 우기(5~8월) 데이터 130개뿐
- 시간대 편향: 낮(5~16시) 172개뿐, 야간/새벽/저녁 위주
- S01, S02 전체가 pseudo-label 대상 (4,846개)
- 중복 없음, 모든 파일 정확히 60초

### ✅ taxonomy_eda 완료 (팀원 작성)

**결과 요약**
- taxonomy 234종 중 train에 존재하는 건 206종
- 28종은 학습 샘플 없음 → train_soundscapes labels에서만 등장 가능
- class 분포: Aves 162종, Amphibia 35종, Insecta 28종, Mammalia 8종, Reptilia 1종

### ✅ train_audio_eda 완료 (팀원 작성)

**결과 요약**
- soundfile.info로 헤더만 읽어 빠르게 메타데이터 확인
- 클래스별 파일 수, 오디오 길이, 샘플레이트, 채널 확인
- iNat 중앙값 duration 14.9초 (짧음) → STEP 5에서 zero-padding 처리

### ✅ train_csv_eda 완료 (팀원 작성)

**결과 요약**
- 35,549행 × 15컬럼
- XC: 23,043개 (269시간, 중앙값 25.8초, 평균 rating 4.0)
- iNat: 12,506개 (75시간, 중앙값 14.9초, rating 모두 0)
- 파일명과 primary_label 폴더명 100% 일치

---

## 디렉토리 구조

```
birdclef-2026/
├── data/                          # 캐글 데이터 (gitignore)
├── notebooks/
│   ├── step_01_class_mapping/
│   │   └── 01_species_mapping.ipynb      ✅ 완료
│   ├── step_02_eda/
│   │   ├── taxonomy_eda.ipynb            ✅ 완료 (팀원)
│   │   ├── train_audio_eda.ipynb         ✅ 완료 (팀원)
│   │   ├── train_csv_eda.ipynb           ✅ 완료 (팀원)
│   │   ├── train_soundscapes_eda.ipynb   ✅ 완료 (동현)
│   │   └── train_soundscapes_labels_eda.ipynb ✅ 완료 (동현)
│   ├── step_03_preprocessing/
│   │   └── 03_preprocessing.ipynb        ✅ 완료
│   ├── step_04_dataset/
│   │   └── 04_dataset.ipynb              ✅ 완료
│   └── artifacts/
│       └── train_audio_metadata.csv      ✅ 완료 (EDA 산출물)
├── output/
│   ├── train_preprocessed.csv           ✅ 완료 (STEP 3)
│   ├── labels_preprocessed.csv          ✅ 완료 (STEP 3)
│   ├── unlabeled_files.csv              ✅ 완료 (STEP 3)
│   ├── train_audio_train.csv            ✅ 완료 (STEP 4)
│   ├── train_audio_val.csv              ✅ 완료 (STEP 4)
│   └── figures/
│       ├── step03_*.png                 ✅ 그래프 3개
│       ├── step04_*.png                 ✅ 그래프 4개
│       ├── train_soundscapes/           ✅ 그래프 6개
│       └── train_soundscapes_labels/    ✅ 그래프 7개
├── src/
│   ├── species_map.py                   ✅ 완료 (STEP 1)
│   ├── dataset.py                       ✅ 완료 (STEP 4)
│   └── train.py                         ⬜ STEP 6
├── .gitignore
└── requirements.txt
```

---

## 브랜치 전략

```
main ← 완성된 코드
├── donghyeon-eda  ← 동현 EDA 작업
└── minugii-eda    ← 팀원 EDA 작업
```

---

## 다음 할 일

1. **STEP 5 오디오 전처리**
   - 멜 스펙트로그램 변환 (128×313)
   - 정규화 (0~1)
   - 5초 청크 분할 + zero-padding
   - 5초 구간 선택 전략 (중간 5초 기준)
   - Silero-VAD 노이즈 제거
   - DataLoader 구성
2. **STEP 6 ResNet50 학습**
   - timm ResNet50 베이스라인
   - BCE + Adam
   - val ROC-AUC 모니터링
   - best_model.pth 저장
