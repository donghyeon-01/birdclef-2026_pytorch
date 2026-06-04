import json
import random
from pathlib import Path

import cv2
import h5py
import librosa
import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

SR            = 32000
N_FFT         = 1024
HOP_LENGTH    = 64
N_MELS        = 128
FMIN          = 40
FMAX          = 15000
TOP_DB        = 80
CHUNK_SAMPLES = SR * 5
TARGET_SHAPE  = (224, 224)


def _pad_or_trim(audio: np.ndarray, length: int) -> np.ndarray:
    if len(audio) < length:
        return np.pad(audio, (0, length - len(audio)))
    return audio[:length]


def _to_melspectrogram(audio: np.ndarray) -> torch.Tensor:
    mel = librosa.feature.melspectrogram(
        y=audio, sr=SR,
        n_fft=N_FFT, hop_length=HOP_LENGTH,
        n_mels=N_MELS, fmin=FMIN, fmax=FMAX
    )
    mel = librosa.power_to_db(mel, ref=np.max, top_db=TOP_DB)
    mel = (mel - mel.mean()) / (mel.std() + 1e-9)
    mel = cv2.resize(mel, TARGET_SHAPE, interpolation=cv2.INTER_LINEAR)
    return torch.from_numpy(mel).unsqueeze(0).float()


class TrainAudioDataset(Dataset):
    """
    train_audio_train.csv 또는 train_audio_val.csv 기반 Dataset.
    - 일반 종: hdf5[filepath] 로드
    - rare 종: 실시간 오디오 로드 → 멜 스펙트로그램 변환 (매 epoch 랜덤 구간)
    - val Dataset은 rare 종이 없으므로 항상 hdf5만 사용
    """

    def __init__(self, csv_path: str | Path, root: str | Path,
                 hdf5_path: str | Path, rare_set: set = None):
        self.df        = pd.read_csv(csv_path)
        self.root      = Path(root)
        self.hdf5_path = str(hdf5_path)
        self.rare_set  = rare_set or set()

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, idx: int):
        row      = self.df.iloc[idx]
        filepath = row["filepath"]
        label    = torch.tensor(json.loads(row["multi_hot_vector"]), dtype=torch.float32)

        if row["primary_label"] in self.rare_set:
            audio, _ = librosa.load(str(self.root / filepath), sr=SR, mono=True)
            audio = audio / (np.max(np.abs(audio)) + 1e-9)
            if len(audio) <= CHUNK_SAMPLES:
                audio = _pad_or_trim(audio, CHUNK_SAMPLES)
            else:
                start = random.randint(0, len(audio) - CHUNK_SAMPLES)
                audio = audio[start: start + CHUNK_SAMPLES]
            spec = _to_melspectrogram(audio)
        else:
            with h5py.File(self.hdf5_path, "r") as hf:
                spec = torch.from_numpy(hf[filepath][:]).float()

        return spec, label


class SoundscapesDataset(Dataset):
    """
    labels_preprocessed.csv 기반 Dataset.
    hdf5 key = "filepath__start__end" (구간별 고유 key)
    """

    def __init__(self, csv_path: str | Path, hdf5_path: str | Path):
        self.df        = pd.read_csv(csv_path)
        self.hdf5_path = str(hdf5_path)

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, idx: int):
        row      = self.df.iloc[idx]
        key      = f"{row['filepath']}__{row['start']}__{row['end']}"
        label    = torch.tensor(json.loads(row["multi_hot_vector"]), dtype=torch.float32)
        with h5py.File(self.hdf5_path, "r") as hf:
            spec = torch.from_numpy(hf[key][:]).float()
        return spec, label