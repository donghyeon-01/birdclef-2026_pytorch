# STEP 5. 오디오 전처리 (Audio → Spectrogram)

## 목표

오디오 파일을 멜 스펙트로그램 이미지로 변환하여 hdf5 파일로 사전 저장한다.
rare 종은 매 epoch마다 실시간 변환으로 다양성을 확보한다.
결과물은 `src/audio_processor.py`에 저장한다.

---

## 입력 파일

| 파일 | 설명 |
|------|------|
| `output/train_audio_train.csv` | train_audio 학습 split |
| `output/train_audio_val.csv` | train_audio 검증 split |
| `output/labels_preprocessed.csv` | soundscapes labeled 전처리 결과 |
| `data/train_audio/` | 오디오 원본 파일 |
| `data/train_soundscapes/` | 현장녹음 원본 파일 |

---

## 출력 파일

| 파일 | 설명 |
|------|------|
| `output/spectrograms.hdf5` | 사전 변환된 멜 스펙트로그램 (일반 종 + soundscapes) |
| `output/figures/step05_*.png` | 발표용 시각화 |

---

## 멜 스펙트로그램 파라미터 (확정)

| 파라미터 | 값 | 근거 |
|----------|-----|------|
| `sr` | 32000 | BirdCLEF 표준 샘플레이트 |
| `n_fft` | 1024 | 세밀한 주파수 해상도, 상위권 검증 조합 |
| `hop_length` | 64 | 세밀한 시간 해상도 |
| `n_mels` | 128 | 표준 멜 밴드 수 |
| `fmin` | 40 | 동물 울음소리 최저 주파수 기준 |
| `fmax` | 15000 | 동물 울음소리 최고 주파수 기준 |
| `top_db` | 80 | log 변환 시 동적 범위 제한 (-inf 방지) |
| `mono` | True | 스테레오 파일 mono 변환 명시 |
| `chunk_sec` | 5 | 5초 청크 고정 |
| `target_shape` | (224, 224) | ResNet50 ImageNet pretrained 입력 크기 |

---

## hdf5 파일 구조

```
output/spectrograms.hdf5
├── attrs (파일 메타데이터)
│   ├── n_fft: 1024
│   ├── hop_length: 64
│   ├── n_mels: 128
│   ├── fmin: 40
│   ├── fmax: 15000
│   ├── sr: 32000
│   ├── top_db: 80
│   └── target_shape: (224, 224)
│
└── key = filepath (CSV의 filepath 컬럼과 1:1 대응)
    data/train_audio/종코드/파일명.ogg  → shape (1, 224, 224) float32
    data/train_audio/종코드/파일명2.ogg → shape (1, 224, 224) float32
    data/train_soundscapes/파일명.ogg   → shape (1, 224, 224) float32
    ...
```

- key가 filepath와 동일 → 별도 인덱스 파일 불필요
- Dataset `__getitem__`에서 `hdf5[row['filepath']]`로 직접 접근

---

## 처리 순서

### 1. rare 종 목록 로드

- `train_audio_train.csv`에서 `primary_label` 기준 파일 수 집계
- 파일 수 ≤ 5인 종을 `rare_set`으로 저장
- 근거: STEP 4와 동일 기준 — 샘플이 적은 종일수록 매 epoch마다 다른 구간을 보여줘야 과적합 방지

---

### 2. 오디오 로드 공통 함수

모든 오디오 로드 시 공통 적용:
- `sr=32000` 강제 리샘플링 — BirdCLEF 표준, 소스 간 샘플레이트 불일치 해결
- `mono=True` 명시 — 스테레오 파일을 mono로 변환
- peak normalization — `audio / (np.max(np.abs(audio)) + 1e-9)` — 소스 간 볼륨 차이 해결

---

### 3. 5초 구간 선택 전략

**일반 종 (파일 수 > 5)**
- 오디오 중간 5초 선택
- 근거: 오디오 시작/끝보다 중간 부분에 핵심 울음소리가 집중되는 경향이 있음. 38위 솔루션(AUC 0.902)에서 중간 5초가 랜덤/전체 방식보다 일관되게 성능이 높았음

**rare 종 (파일 수 ≤ 5)**
- 랜덤 5초 선택 (매 epoch마다 다른 구간)
- hdf5에 사전 저장하지 않고 `__getitem__`에서 실시간 변환
- 근거: 샘플 수가 적은 종은 매 epoch마다 다른 구간을 보여줘서 모델이 동일 패턴에 과적합되는 것을 방지. 38위 솔루션에서 명시적으로 사용한 전략

**soundscapes**
- `start`~`end` 구간 그대로 로드 (이미 5초 구간)
- start/end 시간 문자열 → 초 단위 변환: `h*3600 + m*60 + s`

**zero-padding**
- 5초 미만 청크(주로 iNat 짧은 파일 1,144개)는 `np.pad`로 0을 채워 5초로 맞춤
- 버리지 않고 포함
- **적용 시점**:
  - 일반 종 → hdf5 저장 시 적용 (사전 변환 단계에서 처리)
  - rare 종 → `__getitem__` 실시간 변환 시 적용

---

### 4. Silero-VAD 노이즈 제거

- human speech 구간 감지 후 해당 구간을 0으로 마스킹
- 근거: 2위 솔루션에서 외부 데이터의 speech artifact가 false positive를 유발한다고 명시. train_audio에도 사람 목소리가 포함된 파일이 존재

---

### 5. 멜 스펙트로그램 변환 파이프라인

오디오 5초 구간에 순서대로 적용:

```
librosa.feature.melspectrogram(
    y=audio, sr=32000,
    n_fft=1024, hop_length=64,
    n_mels=128, fmin=40, fmax=15000
)
  ↓
librosa.power_to_db(mel, ref=np.max, top_db=80)
  ↓
mean/std 정규화: (mel - mel.mean()) / (mel.std() + 1e-9)
  ↓
cv2.resize → (224, 224)
  ↓
np.expand_dims → shape (1, 224, 224) float32
```

---

### 6. hdf5 저장 (일반 종 + soundscapes)

- `h5py`로 hdf5 파일 생성
- `hdf5.attrs`에 파라미터 메타데이터 저장
- key = filepath, value = shape (1, 224, 224) float32 배열
- 저장 대상: train_audio 일반 종 전체 (train + val) + soundscapes 전체
- rare 종은 저장 제외 (실시간 변환)
- val의 일반 종도 포함해야 `TrainAudioDataset(val)` 에서 hdf5 접근 가능

---

### 7. Dataset 업데이트 (`src/dataset.py`)

STEP 4에서 만든 골격에 오디오 로드 로직 추가:

**TrainAudioDataset `__getitem__`**
- 일반 종: `hdf5[filepath]` → tensor
- rare 종: 오디오 로드 → 실시간 변환 → tensor
- val용 Dataset은 STEP 4에서 rare 종이 제외됐으므로 항상 hdf5만 사용 (rare 분기 불필요)

**SoundscapesDataset `__getitem__`**
- `hdf5[filepath]` → tensor

**DataLoader 구성**
- train: `ConcatDataset([TrainAudioDataset(train), SoundscapesDataset()])` → DataLoader
- val: `TrainAudioDataset(val)` → DataLoader (전부 hdf5 로드)

---

## 검증 체크리스트

| 체크 | 항목 |
|------|------|
| ☐ | hdf5 key 수 = 일반 종 파일 수 + soundscapes 구간 수 |
| ☐ | hdf5 attrs에 파라미터 8개 저장됐는지 확인 |
| ☐ | 임의 key 로드 후 shape (1, 224, 224) 확인 |
| ☐ | 값 범위 확인 (mean/std 정규화 후 mean≈0, std≈1) |
| ☐ | rare 종 실시간 변환 shape (1, 224, 224) 확인 |
| ☐ | DataLoader batch shape 확인 (B, 1, 224, 224) |
| ☐ | rare 종이 hdf5에 없는지 확인 |
| ☐ | soundscapes key가 `data/train_soundscapes/` prefix로 시작하는지 확인 (train_audio key와 네임스페이스 구분) |

---

## 발표용 시각화 (노트북에서 실행)

### 1. 멜 스펙트로그램 샘플 시각화

- 일반 종 3개, rare 종 3개, soundscapes 3개 각각 멜 스펙트로그램 이미지 표시
- 변환 결과가 시각적으로 올바른지 확인용
- 저장 경로: `output/figures/step05_spectrogram_samples.png`

### 2. 정규화 전후 값 분포 비교 히스토그램

- 정규화 전(raw log-mel)과 후(mean/std) 값 분포를 나란히 표시
- mean/std 정규화 효과 확인용
- 저장 경로: `output/figures/step05_normalization_compare.png`

### 3. 5초 구간 선택 전략별 스펙트로그램 비교

- 동일 파일에서 중간 5초 vs 랜덤 5초 스펙트로그램 나란히 표시
- 구간 선택 전략 차이 시각화
- 저장 경로: `output/figures/step05_chunk_strategy_compare.png`

### 4. hdf5 저장 현황 막대차트

- train_audio 일반 종 / soundscapes 저장 수
- rare 종 (실시간 변환 대상) 수
- 저장 경로: `output/figures/step05_hdf5_coverage.png`

---

## 주의사항

- rare 종 기준 파일 수 ≤ 5는 STEP 4와 동일 기준 유지 — `train_audio_train.csv` 기준으로 계산
- hdf5 예상 파일 크기: 약 27,718개 × (1 × 224 × 224) × 4bytes ≈ **약 5.5GB** — 저장 전 디스크 여유 공간 확인 필수
- hdf5 파일은 멀티프로세싱 환경에서 동시 쓰기 불가 → 저장은 단일 프로세스로, 읽기는 DataLoader worker 수 고려
- `h5py` 파일은 `with h5py.File(..., 'r') as f:` 형태로 열고 닫는 것 필수
- soundscapes start/end 시간 변환: `00:05:00` → `h*3600 + m*60 + s` = 300초
- cv2.resize는 기본적으로 (width, height) 순서 → `(224, 224)` 그대로 사용
- DataLoader `num_workers > 0` 사용 시 hdf5를 `__init__`이 아닌 `__getitem__` 내부에서 열어야 함 (멀티프로세싱 충돌 방지)