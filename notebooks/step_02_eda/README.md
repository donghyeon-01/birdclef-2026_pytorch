# STEP 02. EDA

목적: 데이터 분포를 확인해서 전처리와 학습 전략의 근거를 만듭니다.

## `train.csv`에서 볼 것

- 종별 데이터 수 분포
- `rating` 분포
- `secondary_labels`가 있는 비율
- `class_name` 분포
- `collection`, `author`, `license` 분포
- 오디오 파일 누락 여부
- 오디오 길이 분포

## `train_soundscapes_labels.csv`에서 볼 것

- 라벨이 있는 segment 수
- 파일별 라벨 segment 수
- segment 하나에 들어간 라벨 개수
- 종별 등장 빈도
- 라벨 문자열이 `;`로 묶인 multi-label 형식인지

## 주의할 점

라벨이 없는 soundscape 구간을 바로 "소리가 없는 negative 구간"으로 보면 안 됩니다. 라벨이 누락된 것일 수도 있으므로 처음 학습에는 넣지 않고 따로 관리하는 편이 안전합니다.

