# STEP 6. 1차 학습 (SE-ResNet50)

## 목표

SE-ResNet50 베이스라인 모델을 학습한다.
상위권 기법(GeM Pooling, Differential LR, CosineAnnealingLR, Augmentation)을 최대한 적용한다.
결과물은 `src/train.py`에 저장한다.

---

## 입력 파일

| 파일 | 설명 |
|------|------|
| `output/train_audio_train.csv` | train_audio 학습 split |
| `output/train_audio_val.csv` | train_audio 검증 split |
| `output/labels_preprocessed.csv` | soundscapes labeled 전체 (train only) |
| `output/unlabeled_files.csv` | Background Noise 샘플링 대상 |
| `output/spectrograms.hdf5` | 사전 변환된 멜 스펙트로그램 |
| `src/dataset.py` | TrainAudioDataset / SoundscapesDataset |
| `src/species_map.py` | species2idx / idx2species |

---

## 출력 파일

| 파일 | 설명 |
|------|------|
| `output/best_model.pth` | val ROC-AUC 기준 best model 가중치 |
| `output/train_log.csv` | epoch별 train loss / val ROC-AUC 기록 |
| `output/figures/step06_*.png` | 발표용 시각화 |

---

## 1. 모델 정의

### 백본

- `se_resnet50` (timm) — SE Block 내장 ResNet50
- `pretrained=True` — ImageNet 가중치로 초기화 (전이 학습)
- `in_chans=1` — 멜 스펙트로그램 1채널 입력 (첫 번째 conv layer 자동 교체, 3채널 가중치 평균 내서 초기화)
- `drop_rate=0.2` — Dropout 과적합 방지
- `num_classes=0` — backbone feature 추출용 (FC layer 제거, 직접 정의)

### Multi-layer Feature Extraction + GeM Pooling

- layer3 출력 (1024차원) → GeM Pooling → (1024,)
- layer4 출력 (2048차원) → GeM Pooling → (2048,)
- concat → (3072,)
- 근거: 38위 솔루션(AUC 0.902)에서 layer3+layer4 GeM pooling으로 교체 후 AUC 크게 향상

### GeM Pooling

- Global Average Pooling 대신 사용
- 수식: `(mean(x^p))^(1/p)`, p=3 (학습 가능한 파라미터)
- 특징 맵에서 두드러진 패턴을 더 강하게 반영

### Classifier Head

상위권 솔루션 구조 기반:

```
concat (3072)
  → Linear(3072 → 512)
  → BatchNorm1d(512)
  → LeakyReLU(0.1)
  → Dropout(0.15)
  → Linear(512 → 256)
  → BatchNorm1d(256)
  → LeakyReLU(0.1)
  → Dropout(0.1)
  → Linear(256 → 234)
  → Sigmoid
```

- LeakyReLU(0.1): ReLU 대신 사용, 음수 값도 작게 살려서 dying ReLU 방지
- 2단계 구조(512→256→234): 상위권 솔루션 동일 구조
- Sigmoid: 멀티라벨 분류, 234종 각각 독립 확률

### Feature Map 크기

| 레이어 | 출력 shape |
|--------|------------|
| 입력 | (1, 224, 224) |
| conv1 | (64, 112, 112) |
| layer1 | (256, 56, 56) |
| layer2 | (512, 28, 28) |
| layer3 | (1024, 14, 14) → GeM → (1024,) |
| layer4 | (2048, 7, 7) → GeM → (2048,) |
| concat | (3072,) |
| head | (234,) |

---

## 2. Optimizer / Scheduler 설정

### Optimizer — AdamW (Differential LR)

- backbone (se_resnet50): `lr=1e-4`
- classifier head: `lr=1e-3`
- `weight_decay=1e-4`
- 근거: backbone은 pretrained 가중치 보존, head는 처음부터 학습하므로 높은 lr 적용
- Adam 대신 AdamW 사용: weight decay가 gradient에 영향받지 않고 독립적으로 적용됨

### Scheduler — CosineAnnealingLR (batch 단위)

- warmup: 2 epoch 동안 lr 0 → 목표값 선형 증가
- CosineAnnealingLR: warmup 이후 cosine 곡선으로 감소
- min lr: `1e-6`
- **batch 단위** scheduler step → 2위 솔루션 `CosBatchLR` 동일 방식
- 근거: epoch 단위보다 부드러운 lr 감소, 상위권 표준

### Mixed Precision — bfloat16

- `torch.autocast(device_type='mps', dtype=torch.bfloat16)`
- macOS 14+ 필요 (M5 Pro 환경)
- CUDA fp16과 동일한 메모리 절약 효과
- MPS에서 속도 향상은 제한적이나 batch size 64 유지 가능

### 확정 설정

| 항목 | 값 | 근거 |
|------|-----|------|
| device | `mps` | M5 Pro Apple Silicon |
| batch size | 64 | 2위 솔루션 동일, MPS 효율 |
| max epoch | 50 | 2위, 38위 솔루션 동일 |
| backbone lr | 1e-4 | Differential LR |
| head lr | 1e-3 | Differential LR |
| weight_decay | 1e-4 | AdamW |
| warmup | 2 epoch | |
| min lr | 1e-6 | |
| mixed precision | bfloat16 | macOS 14+ |
| num_workers | 0 | MPS 멀티프로세싱 충돌 방지 |

---

## 3. Augmentation

학습 루프 내 배치 로드 직후 적용. val DataLoader에는 미적용.

### 적용 순서 및 설정

| 순서 | Augmentation | 확률 | 파라미터 | 근거 |
|------|---|---|---|---|
| ① | Background Noise | 50% | weight 0.1~0.3 랜덤 | 2위 솔루션 동일 |
| ② | Time Masking | 50% | max_mask=40 | aug_prob=0.5 상위권 최적값 |
| ③ | Frequency Masking | 50% | max_mask=20 | aug_prob=0.5 상위권 최적값 |
| ④ | Mixup | 50% | alpha=0.15 | 38위 솔루션 동일 |

### Background Noise 상세

- `unlabeled_files.csv`에서 랜덤 파일 선택
- 실시간 오디오 로드 → 멜 스펙트로그램 변환 (STEP 5와 동일 파이프라인)
- `spec = spec + noise * random_weight` (weight 범위: 0.1~0.3)
- 근거: 2위 솔루션(AUC 0.928)에서 soundscape 노이즈 추가가 private LB에서 robust한 모델 생성에 기여

### Mixup 상세

- 배치 내 두 샘플을 `lambda` 비율로 섞기
- `lambda ~ Beta(0.15, 0.15)`
- `spec_mix = lambda * spec_a + (1-lambda) * spec_b`
- `label_mix = lambda * label_a + (1-lambda) * label_b` (soft label 효과)
- 근거: 2위 솔루션에서 Mixup이 private LB에서 유의미한 성능 향상

### 나중에 추가 (2사이클 EfficientNet 단계)

- Random Brightness/Contrast
- Frequency Shift
- High-frequency Boost

---

## 4. 학습 루프

### 손실함수

- `BCEWithLogitsLoss` — Sigmoid + BCE 통합 버전 (수치 안정성)
- 멀티라벨 분류 표준
- 근거: 상위권 ablation study에서 BCEWithLogitsLoss가 FocalLoss보다 단일 모델 기준 더 좋았음

### 학습 루프 구조

```
for epoch in range(max_epochs):

  [Train]
  model.train()
  for batch in tqdm(train_loader, desc=f'Epoch {epoch+1} [Train]'):
    spec, label → mps device
    Augmentation 적용 (BG Noise → Time Mask → Freq Mask → Mixup)
    with autocast(mps, bfloat16):
      output = model(spec)
      loss = BCEWithLogitsLoss(output, label)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    scheduler.step()  ← batch 단위

  [Validation]
  model.eval()
  for batch in tqdm(val_loader, desc=f'Epoch {epoch+1} [Val]'):
    with torch.no_grad():
      output = model(spec)
      preds, labels 수집

  val_roc_auc = roc_auc_score(labels, preds, average='macro')

  [Early Stopping]
  if val_roc_auc > best:
    best = val_roc_auc
    torch.save(model.state_dict(), 'best_model.pth')
    patience = 0
  else:
    patience += 1
    if patience >= 5: break

  train_log.csv에 epoch / train_loss / val_roc_auc / lr 기록
```

### tqdm 출력 예시

```
Epoch 1/50 [Train]: 100%|████████| 540/540 [12:34<00:00]
Epoch 1/50 [Val]:   100%|████████| 106/106 [01:23<00:00]
Epoch 1 | Train Loss: 0.1823 | Val ROC-AUC: 0.7412 | LR: 9.87e-04
```

---

## 5. 검증 및 시각화

### 검증 지표

| 지표 | 설명 |
|------|------|
| val ROC-AUC (macro) | 주 지표, 대회 평가와 동일 |
| train loss | 학습 수렴 확인 |
| rare 종 ROC-AUC | 샘플 수 ≤5 종만 따로 집계 |
| 분류군별 ROC-AUC | Aves / Amphibia / Insecta / Mammalia / Reptilia |

상위권 근거: macro 평균만으로는 어디가 약한지 알 수 없어 분류군별/rare 슬라이스 분석이 필수

### 결과 해석 기준

| val ROC-AUC | 판단 |
|---|---|
| 0.75 미만 | 학습 설정 재검토 필요 |
| 0.75 ~ 0.82 | 베이스라인 정상 범위 |
| 0.82 ~ 0.87 | 좋음 |
| 0.87 이상 | 상위권 수준 |

### 발표용 시각화 (노트북에서 실행)

**① 학습 곡선**
- epoch별 train loss / val ROC-AUC 이중 축 그래프
- Early Stopping 시점 수직선 표시
- 저장 경로: `output/figures/step06_training_curve.png`

**② LR 변화 곡선**
- epoch별 learning rate 변화
- warmup 구간 / cosine 감소 구간 구분 표시
- 저장 경로: `output/figures/step06_lr_curve.png`

**③ 클래스별 ROC-AUC 히스토그램**
- 234종 각각의 ROC-AUC 분포
- rare 종(≤5)과 일반 종 색상 구분
- 저장 경로: `output/figures/step06_per_class_auc.png`

**④ 하위 20종 ROC-AUC 막대차트**
- ROC-AUC 가장 낮은 20종 표시
- 종 코드 + common_name 같이 표시
- pseudo-label 2사이클 집중 개선 대상 확인용
- 저장 경로: `output/figures/step06_worst_classes.png`

**⑤ 분류군별 ROC-AUC 막대차트**
- Aves / Amphibia / Insecta / Mammalia / Reptilia 별 평균 ROC-AUC
- 어떤 분류군이 약한지 확인용
- 저장 경로: `output/figures/step06_taxon_auc.png`

---

## 검증 체크리스트

| 체크 | 항목 |
|------|------|
| ☐ | 첫 번째 batch forward pass 오류 없는지 확인 |
| ☐ | output shape (B, 234) 확인 |
| ☐ | loss가 NaN 또는 inf가 아닌지 확인 |
| ☐ | lr warmup 2 epoch 후 cosine 감소 시작 확인 |
| ☐ | val ROC-AUC가 0.5 이상에서 시작하는지 확인 (0.5 미만이면 문제) |
| ☐ | best_model.pth 저장 확인 |
| ☐ | train_log.csv 기록 확인 |
| ☐ | Early Stopping patience 동작 확인 |

---

## 주의사항

- `BCEWithLogitsLoss`는 Sigmoid를 내부에서 처리 → 모델 출력에 Sigmoid를 별도로 적용하면 안 됨. 단, val/예측 시에는 Sigmoid 적용 필요
- bfloat16 autocast는 forward pass에만 적용 → `loss.backward()`는 autocast 밖에서 실행
- MPS에서 `num_workers=0` 필수 — workers > 0이면 hdf5 멀티프로세싱 충돌
- Background Noise 실시간 변환 시 STEP 5와 동일한 파이프라인 사용 (sr=32000, mono=True, peak norm, power_to_db, mean/std 정규화, resize 224×224)
- Mixup 적용 시 label이 0/1이 아닌 soft label이 되므로 BCEWithLogitsLoss는 그대로 사용 가능 (soft label 지원)
- `roc_auc_score`에서 val에 등장하지 않는 클래스(모든 label=0)는 자동 skip — 정상
- rare 종(≤5)은 val에 없으므로 rare 종 ROC-AUC는 train 데이터 기준으로만 별도 계산
- scheduler.step()을 batch 단위로 호출할 경우 total_steps = len(train_loader) * max_epochs로 설정
- `export PYTORCH_ENABLE_MPS_FALLBACK=1` 터미널에서 설정 필수 — MPS 미지원 연산 CPU fallback
- GeM pooling의 p 파라미터는 학습 가능 → optimizer에 포함되어야 함
- train_log.csv는 매 epoch 즉시 저장 — 학습 중단 시 복구 가능하도록
EOF