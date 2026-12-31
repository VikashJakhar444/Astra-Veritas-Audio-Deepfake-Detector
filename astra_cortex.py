"""
ASTRA PROTOCOL :: CORTEX [V305.0 - GOD MODE]
MODULE: GENETIC SELF-EVOLUTION ENGINE
TARGET: VERITAS v255.0 CONFIG
STATUS: AGGRESSIVE EVOLUTION
"""
import os
import random
import re
import shutil
import importlib.util
import sys
import numpy as np
import time
from typing import Dict, List, Any

# --- SILENCE OUTPUT ---
sys.stderr = open(os.devnull, 'w')

# DYNAMIC IMPORT OF VERITAS
spec = importlib.util.spec_from_file_location("veritas_v50", "veritas_v50.py")
veritas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(veritas)

class AstraCortex:
    def __init__(self):
        self.config_path = "veritas_v50.py"
        self.real_dir = "TRAINING_REAL"
        self.fake_dir = "TRAINING_FAKE"
        
        # OMNI-FORMAT SUPPORT
        self.valid_exts = ('.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac', '.wma', '.aiff', '.opus')
        
        # GENES: THESE MUST MATCH 'VeritasConfig' EXACTLY
        self.genes = [
            "JITTER_MIN", 
            "JITTER_MAX",
            "ENTROPY_MIN_HUMAN",
            "ENTROPY_MAX_HUMAN",
            "JERK_MIN",
            "JERK_MAX",
            "PHASE_JITTER_MIN",
            "BENFORD_MIN_DEV",
            "OXYGEN_MIN_THRESHOLD",
            "ROLLOFF_MIN",
            "DC_OFFSET_MIN"
        ]

    def _setup_training_ground(self):
        if not os.path.exists(self.real_dir): os.makedirs(self.real_dir)
        if not os.path.exists(self.fake_dir): os.makedirs(self.fake_dir)

    def _evaluate_fitness(self, engine, debug=False) -> float:
        """
        FITNESS = (Avg Fake Score) - (Avg Real Score)
        Target: Fake -> 100, Real -> 0.
        """
        real_scores = []
        fake_scores = []
        
        # 1. Scan Real (Collateral Damage Check)
        for f in os.listdir(self.real_dir):
            if f.lower().endswith(self.valid_exts):
                res = engine.analyze_file(os.path.join(self.real_dir, f))
                s = res.get('score', 100)
                # FATAL FAIL: If a real human is flagged as Fake (>60), this mutation is TRASH.
                if s > 60: return -1000.0 
                real_scores.append(s)

        # 2. Scan Fake (Detection Check)
        for f in os.listdir(self.fake_dir):
            if f.lower().endswith(self.valid_exts):
                res = engine.analyze_file(os.path.join(self.fake_dir, f))
                s = res.get('score', 0)
                fake_scores.append(s)

        if not real_scores: 
            # If no real files, we assume perfect safety (Dangerous but needed if empty)
            avg_real = 0.0
        else:
            avg_real = np.mean(real_scores)

        if not fake_scores:
            return 0.0
        
        avg_fake = np.mean(fake_scores)
        
        if debug:
            print(f"   [STATS] Real Avg: {avg_real:.1f} | Fake Avg: {avg_fake:.1f}")

        # Fitness = Detection Rate - False Positive Rate
        return avg_fake - (avg_real * 2) # Penalize False Positives heavily

    def _mutate_config(self, original_cfg):
        mutation = original_cfg
        gene = random.choice(self.genes)
        
        if not hasattr(original_cfg, gene): return mutation, gene, 0.0
        
        current_val = getattr(original_cfg, gene)
        
        # GOD MODE: Mutate by +/- 50% (Aggressive Search)
        change = current_val * random.uniform(-0.50, 0.50)
        new_val = current_val + change
        
        # Safety Clamping
        if new_val < 0.0000001: new_val = 0.0000001
        
        setattr(mutation, gene, new_val)
        return mutation, gene, new_val

    def _patch_source_code(self, param, new_value):
        print(f"[+] CORTEX: PATCHING KERNEL -> {param} = {new_value:.4f}")
        
        with open(self.config_path, 'r') as f: lines = f.readlines()
        
        new_lines = []
        
        # Regex to find "PARAM: type = value" or "PARAM = value"
        regex = r"^\s+" + re.escape(param) + r"[:\s].*="
        
        for line in lines:
            if re.search(regex, line):
                indent = line.split(param)[0]
                # Maintain type hint if present
                if ":" in line.split("=")[0]:
                    new_lines.append(f"{indent}{param}: float = {new_value:.4f}\n")
                else:
                    new_lines.append(f"{indent}{param} = {new_value:.4f}\n")
            else:
                new_lines.append(line)
                
        with open(self.config_path, 'w') as f:
            f.writelines(new_lines)
            
        # Hot Reload to verify
        importlib.reload(veritas)

    def evolve(self, generations=50):
        print(f"[*] CORTEX GOD MODE STARTING ({generations} Cycles)...")
        self._setup_training_ground()
        
        # BASELINE CHECK
        engine = veritas.AudioForensicsEngine()
        baseline = self._evaluate_fitness(engine, debug=True)
        print(f"[*] CURRENT SYSTEM EFFICIENCY: {baseline:.2f}")
        
        best_fitness = baseline
        
        for i in range(generations):
            # Create a mutant engine
            test_engine = veritas.AudioForensicsEngine()
            
            # Apply mutation in memory
            mutated_cfg, gene, val = self._mutate_config(test_engine.cfg)
            test_engine.cfg = mutated_cfg
            
            fitness = self._evaluate_fitness(test_engine)
            
            # If better, keep it and PATCH
            if fitness > best_fitness:
                print(f"[!] GEN {i+1}: IMPROVEMENT! {gene} -> {val:.4f} (New Eff: {fitness:.2f})")
                self._patch_source_code(gene, val)
                best_fitness = fitness
                
                # RE-LOAD to bake in the change for next gen
                importlib.reload(veritas) 
            else:
                pass # Weak mutation died

        print(f"[*] EVOLUTION COMPLETE. Final Efficiency: {best_fitness:.2f}")

if __name__ == "__main__":
    cortex = AstraCortex()
    
    # Safety Check
    fake_count = len(os.listdir(cortex.fake_dir))
    if fake_count > 0:
        cortex.evolve()
    else:
        print(f"[!] TRAINING DATA MISSING in {cortex.fake_dir}")
        print("    Run 'astra_red_team.py' first to generate targets.")