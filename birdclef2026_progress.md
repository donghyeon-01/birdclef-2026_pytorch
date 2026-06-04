# BirdCLEF 2026 프로젝트 진행상황

## 프로젝트 개요

- **대회**: Kaggle BirdCLEF+ 2026
- **목표**: 브라질 판타날 습지 현장 녹음에서 234종 자동 식별
- **평가지표**: 클래스별 ROC-AUC
- **팀 구성**: 동현(donghyeon-01) + 팀원(minugii)
- **GitHub**: https://github.com/donghyeon-01/birdclef-2026

---

## 기술 스택

- **언어**: Python 3.13
- **라이브러리**: PyTorch, librosa, numpy, pandas, matplotlib, seaborn, scikit-learn, timm, h5py, cv2
- **환경**: VSCode + Jupyter Notebook
- **가상환경**: `venv/bird` (python -m venv venv/bird)
- **활성화**: `source venv/bird/bin/activate`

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
  학습 데이터 ① : train_audio_train.csv (stratified split 80%, rare 종 ≤5 전부 train)
  학습 데이터 ② : labels_preprocessed.csv 전체 (soundscapes, val 미사용)
  val : train_audio_val.csv (stratified split 20%, rare 종 제외)
  PyTorch Dataset 클래스 정의 (TrainAudioDataset / SoundscapesDataset)
  → src/dataset.py

STEP 5. 전처리 (오디오 → 스펙트로그램) ✅ 완료
  librosa 오디오 로드 (sr=32000, mono=True)
  peak normalization (소스 간 볼륨 차이 해결)
  5초 구간 선택: 일반 종 중간 5초 / rare 종 랜덤 5초
  zero-padding (5초 미만 청크, iNat 1,144개)
  Silero-VAD (human speech 제거)
  멜 스펙트로그램 변환 (n_fft=1024, hop_length=64, n_mels=128, fmin=40, fmax=15000)
  log-mel 변환 (power_to_db, top_db=80)
  mean/std 정규화
  resize → (224, 224)
  hdf5 사전 저장 (일반 종 + soundscapes, rare 종은 실시간 변환)
  → output/spectrograms.hdf5 (~6.9GB)

── 1사이클 (ResNet50 베이스라인) ──────────────────────────

STEP 6. 1차 학습 (PyTorch ResNet50) ← 다음
  timm ResNet50 (pretrained=True, full fine-tuning)
  Differential Learning Rate (backbone 1e-4 / FC 1e-3)
  CosineAnnealingLR + warmup
  BCE + Adam + Weight Decay
  ConcatDataset(TrainAudioDataset + SoundscapesDataset) → DataLoader
  Early Stopping (val ROC-AUC 기준)
  best_model.pth 저장

STEP 7. Pseudo-label 생성
  라벨 없는 soundscape 구간 (unlabeled_files.csv, 10,592개 파일)
  best_model.pth로 예측 → 확률 높은 구간만 임시 라벨

STEP 8. 2차 학습
  기존 데이터 + pseudo-label → 최종 모델 완성

STEP 9. 예측 및 제출
  test_soundscapes/ → 5초 분할 → 234종 확률
  sample_submission.csv 형식 맞춰 submission.csv 제출
  → 결과 확인

── 2사이클 (EfficientNet-B0 업그레이드) ─────────────────────

  1사이클 결과 확인 후 EfficientNet-B0으로 모델 교체
  STEP 6~9 반복
```

---

## 모델 구조 (확정)

```
입력: 멜 스펙트로그램 (1채널, 224×224)
  ↓
ResNet50 백본 (timm, pretrained=True, full fine-tuning)
  ↓
Global Average Pooling
  ↓
FC Layer → Dense(234) + Sigmoid
  ↓
출력: 234종 각각 확률값 (멀티라벨 분류)

손실함수: BinaryCrossentropy (BCE)
옵티마이저: Adam
  - backbone lr: 1e-4
  - FC layer lr: 1e-3
스케줄러: CosineAnnealingLR + warmup
```

> 1사이클: ResNet50 베이스라인 (STEP 6~9 완료 후)
> 2사이클: EfficientNet-B0으로 모델 교체 후 STEP 6~9 반복

---

## 스펙트로그램 파라미터 (확정)

| 파라미터 | 값 |
|----------|-----|
| sr | 32000 |
| n_fft | 1024 |
| hop_length | 64 |
| n_mels | 128 |
| fmin | 40 |
| fmax | 15000 |
| top_db | 80 |
| target_shape | (224, 224) |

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

### train_preprocessed.csv
- XC rating < 3.0 제거 후 최종 통합
- iNat rating=0 전체 유지 (iNat 정책상 0, 저품질 아님)
- secondary_labels 파싱 완료 (ast.literal_eval)
- multi_hot_vector 생성 완료 (길이 234, JSON 문자열)
- filepath / collection / rating / duration_sec 컬럼 포함
- train에 존재하는 종: 206종 (taxonomy 234종 중 28종 미존재 — 정상)

### labels_preprocessed.csv
- 중복 제거 완료: 1,478행 → 739행
- primary_label ';' 파싱 완료
- multi_hot_vector 생성 완료
- 멀티 종 구간 89.4% → BCE Loss + Sigmoid 전략 확정

### unlabeled_files.csv
- pseudo-label 대상 10,592개 파일 목록

---

## 데이터셋 구성 결과 (STEP 4 완료)

| 구분 | 파일 수 |
|------|---------|
| train_audio 일반 종 (train) | 26,979개 |
| train_audio rare 종 (train, ≤5) | 72개 (22종) |
| train_audio val | 6,750개 |
| soundscapes labeled (train only) | 739개 구간 |
| hdf5 저장 대상 | 34,468개 |

- rare 종 기준: 파일 수 ≤ 5 (22종, 72개)
- val에 rare 종 없음 → val은 항상 hdf5에서 로드
- ConcatDataset 구성: TrainAudioDataset + SoundscapesDataset

---

## EDA 완료 현황

### ✅ train_soundscapes_labels EDA 완료
- 전체 1478개 구간 (중복 포함) → 실제 고유 구간 739개
- 멀티 종 구간 89.4% → BCE Loss + Sigmoid 전략 확정
- 클래스 불균형 심각 (333배 차이)
- taxonomy 매칭 100%

### ✅ train_soundscapes EDA 완료
- 전체 파일: 10,658개 (모두 60초)
- 고유 사이트: 23개 (S01~S23), S22 압도적 (3,383개)
- S01, S02 전체가 pseudo-label 대상 (4,846개)

### ✅ taxonomy_eda 완료 (팀원)
- taxonomy 234종 중 train에 존재하는 건 206종
- class 분포: Aves 162종, Amphibia 35종, Insecta 28종, Mammalia 8종, Reptilia 1종

### ✅ train_audio_eda 완료 (팀원)
- iNat 중앙값 duration 14.9초 → STEP 5 zero-padding 처리

### ✅ train_csv_eda 완료 (팀원)
- XC: 23,043개 (평균 rating 4.0) / iNat: 12,506개 (rating 모두 0)

---

## 디렉토리 구조

```
birdclef-2026/
├── data/                        # 캐글 데이터 (gitignore)
├── notebooks/
│   ├── taxonomy_eda.ipynb               ✅ 완료 (팀원)
│   ├── train_audio_eda.ipynb            ✅ 완료 (팀원)
│   ├── train_csv_eda.ipynb              ✅ 완료 (팀원)
│   ├── train_soundscapes_eda.ipynb      ✅ 완료 (동현)
│   ├── train_soundscapes_labels_eda.ipynb ✅ 완료 (동현)
│   ├── 03_preprocessing.ipynb          ✅ 완료 (동현)
│   ├── 04_dataset.ipynb                ✅ 완료 (동현)
│   ├── 05_audio_preprocessing.ipynb    ✅ 완료 (동현)
│   └── artifacts/
│       └── train_audio_metadata.csv    ✅ 완료 (EDA 산출물)
├── output/
│   ├── train_preprocessed.csv          ✅ 완료
│   ├── labels_preprocessed.csv         ✅ 완료
│   ├── unlabeled_files.csv             ✅ 완료
│   ├── train_audio_train.csv           ✅ 완료
│   ├── train_audio_val.csv             ✅ 완료
│   ├── spectrograms.hdf5               ✅ 완료 (~6.9GB)
│   └── figures/
│       ├── train_soundscapes/          ✅ 그래프 6개
│       └── train_soundscapes_labels/   ✅ 그래프 7개
├── src/
│   ├── species_map.py                  ✅ 완료 (STEP 1)
│   ├── preprocessing.py                ✅ 완료 (STEP 3)
│   ├── dataset.py                      ✅ 완료 (STEP 4/5)
│   └── train.py                        ⬜ STEP 6
├── venv/bird/               # 가상환경 (gitignore)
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

1. **STEP 5 검증 완료** (진행 중)
   - hdf5 검증 셀 7개 전부 ✅ 확인
2. **STEP 6~9 (1사이클) ResNet50**
   - timm ResNet50 (pretrained=True, full fine-tuning)
   - Differential Learning Rate (backbone 1e-4 / FC 1e-3)
   - CosineAnnealingLR + warmup (1~3 epoch)
   - BCE + Adam + Weight Decay (1e-4)
   - Early Stopping (val ROC-AUC 기준)
   - Pseudo-label 생성 → 2차 학습 → 제출
3. **STEP 6~9 (2사이클) EfficientNet-B0**
   - 1사이클 결과 확인 후 모델 교체
   - STEP 6~9 반복
