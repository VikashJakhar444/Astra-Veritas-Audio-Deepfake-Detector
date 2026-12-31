# Astra Veritas — Audio Deepfake Detector

An experimental Python & C++ acoustic forensics prototype built to explore audio deepfake detection.

## Contents
- `astra_core/` — core forensic analysis modules
- `astra_accelerator.cpp` — C++ acceleration component
- `astra_cortex.py`, `astra_gatekeeper.py`, `astra_horizon.py`, `astra_loader.py`, `astra_neural.py`, `veritas_v50.py` — pipeline & prototype scripts
- `astra_weights.pth` — pretrained model weights (ready for inference without retraining)
- `Documentation/` & `astra_manual.txt` — architecture and usage notes
- `requirements.txt` — Python dependencies

> Note: Runtime logs and local training/evidence directories are intentionally excluded from this repository.
