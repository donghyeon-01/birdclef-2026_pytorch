# STEP 1. Species Mapping (클래스 매핑)

## 목표

`taxonomy.csv` 기준 234종 전체에 대해 `species2idx` 딕셔너리를 생성한다.
이후 모든 step에서 이 딕셔너리를 import해서 label vector 생성에 활용한다.

---

## 핵심 원칙

- **`taxonomy.csv` 기준** — `sample_submission.csv` 기준 아님
- **234종 전체 포함** — train에 없는 28종도 반드시 포함
- **인덱스 순서 고정** — taxonomy 행 순서 그대로 (shuffle 금지)

---

## 파일 위치

```
src/
└── species_map.py   ← 이 step의 결과물
```

---

## 검증 체크리스트

실행 후 아래 항목 확인:

| 체크 | 항목 |
|------|------|
| ☐ | `len(species2idx) == 234` |
| ☐ | 인덱스 범위 0~233 (중복/누락 없음) |
| ☐ | train에 없는 28종도 포함됐는지 확인 |
| ☐ | 역방향 정합성 확인 (`idx2species`) |

---

## 발표용 시각화 코드 (노트북 실행)

### 1. 분류군별 파이차트 (Aves/Amphibia/Insecta/Mammalia/Reptilia 비율)

```python
import pandas as pd
import matplotlib.pyplot as plt

taxonomy_df = pd.read_csv('data/taxonomy.csv')
class_counts = taxonomy_df['class_name'].value_counts()

fig, ax = plt.subplots(figsize=(7, 7))
ax.pie(
    class_counts,
    labels=class_counts.index,
    autopct='%1.1f%%',
    startangle=140
)
ax.set_title('Species Distribution by Class (234 species)')
plt.tight_layout()
plt.savefig('output/figures/step01_class_distribution_pie.png', dpi=150)
plt.show()
```

### 2. train 존재 여부 막대차트 (206종 vs 28종)

```python
import pandas as pd
import matplotlib.pyplot as plt

taxonomy_df = pd.read_csv('data/taxonomy.csv')
train_df = pd.read_csv('data/train.csv')

train_species = set(train_df['primary_label'].unique())
all_species = set(taxonomy_df['primary_label'].unique())

in_train = len(train_species & all_species)
not_in_train = len(all_species - train_species)

fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(['In train_audio', 'Not in train_audio'], [in_train, not_in_train], color=['#4C72B0', '#DD8452'])
ax.bar_label(bars, fmt='%d')
ax.set_ylabel('Number of species')
ax.set_title('Species Coverage in train_audio (out of 234)')
plt.tight_layout()
plt.savefig('output/figures/step01_train_coverage.png', dpi=150)
plt.show()
```

### 3. species2idx 샘플 테이블 출력

```python
import pandas as pd

taxonomy_df = pd.read_csv('data/taxonomy.csv')
species2idx = {row['primary_label']: idx for idx, row in taxonomy_df.iterrows()}

sample_df = taxonomy_df[['primary_label', 'common_name', 'class_name']].copy()
sample_df.insert(0, 'idx', range(len(sample_df)))
print(sample_df.head(10).to_string(index=False))
```

---

## 주의사항

- `sample_submission.csv`에 없는 종이 `species2idx`에 있을 수 있음 → 정상
- taxonomy 행 순서가 인덱스 기준이므로 **taxonomy.csv를 임의로 정렬하면 안 됨**
- Step 1은 딕셔너리 생성만 — 실제 label vector는 Step 3~4에서 생성
- `idx2species`(역방향 딕셔너리)도 함께 생성 — Step 9 제출 시 활용