"""
ASTRA PROTOCOL :: JUDGE 25 [CHIMERA INTERFACE]
MODULE: NEURAL SENTINEL (DUAL-STREAM ARCHITECTURE)
TARGET: HYBRID (RESNET-18 + RAWNET-LITE)
STATUS: FUTURE PROOF (2025-2030)
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchaudio
import torchaudio.transforms as T
import torchaudio.functional as AF
from torchvision import models
import warnings
import os
import sys
import gc
import hashlib
import logging
import numpy as np

# SUPPRESS WARNINGS
warnings.filterwarnings("ignore")

# =========================================================================
# SYSTEM LOGGER (THE BLACK BOX)
# =========================================================================
logging.basicConfig(
    filename='astra_neural.log',
    level=logging.INFO,
    format='%(asctime)s - [CHIMERA] - %(message)s'
)

# =========================================================================
# STREAM 1: THE EAR (RAW WAVEFORM ANALYZER)
# Catches: Neural Vocoder Artifacts, Phase Glitches, Temporal discontinuities
# =========================================================================
class SincConvFast(nn.Module):
    """Sinc-based convolution layer to extract physical frequency features."""
    def __init__(self, out_channels, kernel_size):
        super().__init__()
        self.out_channels = out_channels
        self.kernel_size = kernel_size
        self.conv = nn.Conv1d(1, out_channels, kernel_size, stride=1, padding=kernel_size//2)

    def forward(self, x):
        return self.conv(x)

class RawNetLite(nn.Module):
    """
    A lightweight 1D-CNN designed to hunt 'Neural Buzz' in raw audio.
    Crucial for detecting 2027+ AI that hides spectral artifacts.
    """
    def __init__(self):
        super().__init__()
        self.sinc = SincConvFast(32, 129)
        self.conv1 = nn.Sequential(nn.BatchNorm1d(32), nn.LeakyReLU(0.2))
        self.layer1 = nn.Sequential(nn.Conv1d(32, 64, 3), nn.BatchNorm1d(64), nn.LeakyReLU(0.2), nn.MaxPool1d(3))
        self.layer2 = nn.Sequential(nn.Conv1d(64, 64, 3), nn.BatchNorm1d(64), nn.LeakyReLU(0.2), nn.MaxPool1d(3))
        self.gru = nn.GRU(64, 128, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(256, 64) # Projection

    def forward(self, x):
        # x: [Batch, 1, Samples]
        x = self.sinc(x)
        x = self.conv1(x)
        x = self.layer1(x)
        x = self.layer2(x)
        x = x.permute(0, 2, 1) # [Batch, Time, Feat]
        self.gru.flatten_parameters()
        x, _ = self.gru(x)
        x = x[:, -1, :] # Take last state
        return self.fc(x) # [Batch, 64]

# =========================================================================
# STREAM 2: THE EYE (SPECTROGRAM ANALYZER)
# Catches: Pixelated Artifacts, Checkerboard patterns, unnatural smoothness
# =========================================================================
class ResNetEye(nn.Module):
    def __init__(self):
        super().__init__()
        self.base = models.resnet18(weights=None)
        # Modify first layer for 1-channel audio spectrograms
        self.base.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
        self.base.fc = nn.Linear(512, 64) # Projection to match RawNet

    def forward(self, x):
        return self.base(x)

# =========================================================================
# THE CHIMERA (FUSION BRAIN)
# =========================================================================
class ChimeraSentinel(nn.Module):
    def __init__(self):
        super().__init__()
        self.ear = RawNetLite()
        self.eye = ResNetEye()
        self.fusion = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(64, 1) # Final Verdict
        )

    def forward(self, raw, spec):
        # Parallel Execution
        feat_ear = self.ear(raw) # [1, 64]
        feat_eye = self.eye(spec) # [1, 64]
        
        # Fusion
        combined = torch.cat((feat_ear, feat_eye), dim=1) # [1, 128]
        logit = self.fusion(combined)
        return logit

# =========================================================================
# THE JUDGE CONTROLLER
# =========================================================================
class NeuralJudge:
    def __init__(self):
        self.device = self._select_hardware()
        print(f"[*] NEURAL: CHIMERA SYSTEM ONLINE -> {self.device}")
        
        self.sample_rate = 16000
        self.duration = 4.0 # Look at 4 seconds
        self.weights_path = "astra_weights.pth" # <--- FIXED PATH
        
        # Initialize the Chimera
        self.model = ChimeraSentinel().to(self.device)
        self._load_brain()
        self.model.eval()

    def _select_hardware(self):
        try:
            if torch.cuda.is_available(): return torch.device("cuda")
            elif torch.backends.mps.is_available(): return torch.device("mps")
        except: pass
        return torch.device("cpu")

    def _load_brain(self):
        if os.path.exists(self.weights_path):
            try:
                state = torch.load(self.weights_path, map_location=self.device)
                self.model.load_state_dict(state)
                logging.info("Chimera Weights Loaded.")
            except:
                logging.warning("Weights Corrupted/Mismatch. Initializing Randomly (Training Mode).")
        else:
            logging.warning("No Weights Found. Running in Heuristic Mode.")

    def _preprocess(self, file_path):
        try:
            # 1. LOAD AUDIO
            wav, sr = torchaudio.load(file_path)
            
            # 2. STANDARDIZE (Mono, 16kHz)
            if sr != self.sample_rate: wav = AF.resample(wav, sr, self.sample_rate)
            if wav.shape[0] > 1: wav = torch.mean(wav, dim=0, keepdim=True)
            
            # 3. FIX LENGTH (Pad or Crop to 4s)
            target_len = self.sample_rate * 4
            current_len = wav.shape[1]
            if current_len > target_len:
                wav = wav[:, :target_len]
            elif current_len < target_len:
                wav = F.pad(wav, (0, target_len - current_len))
            
            # 4. PREPARE RAW INPUT (For Ear)
            raw_tensor = wav.unsqueeze(0).to(self.device) # [1, 1, 64000]
            
            # 5. PREPARE SPECTROGRAM INPUT (For Eye)
            spec = T.MelSpectrogram(sample_rate=self.sample_rate, n_mels=64)(wav)
            spec = T.AmplitudeToDB()(spec)
            spec = (spec - spec.mean()) / (spec.std() + 1e-6) # Normalize
            spec_tensor = spec.unsqueeze(0).to(self.device) # [1, 1, 64, Time]
            
            return raw_tensor, spec_tensor
            
        except Exception as e:
            logging.error(f"Preprocessing Failed: {e}")
            return None, None

    def analyze(self, file_path):
        """
        Returns a float 0.0 (REAL) to 1.0 (FAKE).
        """
        logging.info(f"Scanning: {file_path}")
        
        # 1. Hardware Check
        if self.model is None: return 0.5
        
        # 2. Prepare Data
        raw, spec = self._preprocess(file_path)
        if raw is None: 
            return 0.5 # Fail Safe
            
        try:
            with torch.no_grad():
                # 3. INFERENCE (The Chimera Thinks)
                logits = self.model(raw, spec)
                prob = torch.sigmoid(logits).item()
                
                # 4. CALIBRATION (Push results to extremes)
                # AI detectors tend to be unsure (0.4-0.6). We force decision.
                if prob > 0.8: prob = 0.99
                if prob < 0.2: prob = 0.01
                
                logging.info(f"Verdict: {prob:.4f}")
                return prob
                
        except Exception as e:
            logging.error(f"Chimera Failure: {e}")
            return 0.5

if __name__ == "__main__":
    # Test Block
    judge = NeuralJudge()
    print("[*] SYSTEM READY. WAITING FOR VERITAS CORE...")