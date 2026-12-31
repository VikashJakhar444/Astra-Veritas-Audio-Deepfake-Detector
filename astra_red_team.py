"""
ASTRA PROTOCOL :: RED TEAM [V300.0]
MODULE: ADVERSARIAL GENERATOR
STRATEGY: NEURAL SMOOTHING + PHASE ATTACKS (Anti-Veritas)
STATUS: ACTIVE
"""
import os
import random
import shutil
import soundfile as sf
import librosa
import numpy as np
import warnings
import sys
from scipy.ndimage import gaussian_filter1d
from datetime import datetime
from veritas_v50 import AudioForensicsEngine

# SILENCE
warnings.filterwarnings("ignore")
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"
sys.stderr = open(os.devnull, 'w')

class AstraRedTeam:
    def __init__(self):
        self.output_dir = "RED_TEAM_ATTACKS"
        self.target_folder = "TRAINING_FAKE" # STRICT TARGET
        
        # OMNI-FORMAT SUPPORT
        self.valid_exts = ('.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac', '.wma', '.aiff', '.opus')
        
        self._init_infrastructure()
        self.engine = AudioForensicsEngine()

    def _init_infrastructure(self):
        if not os.path.exists(self.output_dir): os.makedirs(self.output_dir)
        if not os.path.exists(self.target_folder): 
            print(f"[!] ERROR: '{self.target_folder}' folder missing.")
            os.makedirs(self.target_folder)

    def _adversarial_mutation(self, y, sr, aggression_level):
        """ 
        V300 ATTACK ENGINE: Mimics High-End AI (ElevenLabs/Sora)
        Instead of 'Glitching', we 'Smooth' and 'Phase Shift'.
        """
        y_mut = y.copy()
        tactics = []
        
        # 1. NEURAL SMOOTHING (Gaussian Blur) - Simulates Diffusion AI
        if random.random() < 0.5:
            sigma = random.uniform(0.5, 2.0) * aggression_level
            y_mut = gaussian_filter1d(y_mut, sigma=sigma)
            tactics.append("DIFFUSION_BLUR")

        # 2. PHASE SHIFT (The Vocoder Killer)
        if random.random() < 0.5:
            # Shift phase by small amount to kill Phase Jitter detection
            S = librosa.stft(y_mut)
            angle_shift = random.uniform(-0.1, 0.1) * aggression_level
            S_shifted = S * np.exp(1j * angle_shift)
            y_mut = librosa.istft(S_shifted)
            tactics.append("PHASE_MASK")

        # 3. QUANTIZATION NOISE (Simulate Codec)
        if random.random() < 0.4:
            bits = random.randint(8, 14)
            y_mut = np.round(y_mut * (2**bits)) / (2**bits)
            tactics.append(f"QUANT_{bits}BIT")

        if not tactics: tactics.append("RAW_INJECTION")
        return y_mut, "+".join(tactics)

    def engage_batch(self, attempts_per_file=5):
        # 1. GET ALL FILES (OMNI-FORMAT)
        targets = [f for f in os.listdir(self.target_folder) if f.lower().endswith(self.valid_exts)]
        
        if not targets:
            print(f"[!] RED TEAM IDLE: No supported audio files found in '{self.target_folder}'.")
            return

        print(f"\n{'='*60}")
        print(f"[*] RED TEAM V300 ENGAGED: {len(targets)} TARGETS | MODE: STEALTH")
        print(f"{'='*60}\n")

        total_bypasses = 0

        # 2. LOOP THROUGH EVERY FILE
        for idx, filename in enumerate(targets):
            filepath = os.path.join(self.target_folder, filename)
            
            try:
                y, sr = librosa.load(filepath, sr=None)
            except:
                print(f"   [!] Failed to load {filename}")
                continue

            # Attack this specific file
            for i in range(attempts_per_file):
                aggression = 0.5 + (i / 10.0) # Subtle attacks first
                y_mut, tactic = self._adversarial_mutation(y, sr, aggression)
                
                # Save temp attack file
                temp_name = f"attack_{filename}_{i}.wav"
                temp_path = os.path.join(self.output_dir, temp_name)
                sf.write(temp_path, y_mut, sr)
                
                # CHECK SCORE (Can we fool Veritas?)
                result = self.engine.analyze_file(temp_path)
                score = result['score']
                
                # IF SCORE < 50, IT PASSED AS "REAL" -> WE FOUND A HOLE
                if score < 50:
                    print(f"   [!!!] VULNERABILITY FOUND | Score: {score} (Human) | Method: {tactic}")
                    # Save as a "Super Fake" for Cortex to learn from
                    save_name = f"SUPERFAKE_{int(datetime.now().timestamp())}_{filename}"
                    shutil.copy(temp_path, os.path.join(self.target_folder, save_name))
                    total_bypasses += 1
                else:
                    # Veritas caught it
                    pass 

        print(f"\n{'='*60}")
        print(f"[*] MISSION COMPLETE. New Vulnerabilities: {total_bypasses}")
        if total_bypasses > 0:
            print("[*] CRITICAL: Run 'astra_cortex.py' to patch physics engine.")
        print(f"{'='*60}")

if __name__ == "__main__":
    red = AstraRedTeam()
    red.engage_batch()