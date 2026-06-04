# STEP 00. 원본 파일 확인

목적: 대회 원본 파일이 모두 준비되어 있는지 확인하고, 각 파일이 어떤 역할을 하는지 정리합니다.

## 확인할 파일

- `data/sample_submission.csv`: 최종 제출 파일 형식입니다. 모델 출력 클래스 234개의 순서 기준입니다.
- `data/taxonomy.csv`: 234개 클래스의 메타데이터입니다. 과학명, 일반명, 분류군을 확인할 때 사용합니다.
- `data/train.csv`: `train_audio/`와 연결되는 학습 메타데이터입니다.
- `data/train_audio/`: 종별 개별 녹음 오디오입니다. 첫 baseline의 주요 학습 데이터입니다.
- `data/train_soundscapes_labels.csv`: soundscape 안에서 라벨이 있는 구간 정보입니다.
- `data/train_soundscapes/`: 긴 현장 녹음 오디오입니다.
- `data/test_soundscapes/`: 최종 예측 대상 오디오입니다.

## 확인할 내용

- CSV 파일 row 수
- CSV 컬럼 구조
- 오디오 파일 개수
- 누락된 파일이 있는지
- `sample_submission.csv`에서 `row_id`를 제외한 클래스 컬럼이 234개인지

