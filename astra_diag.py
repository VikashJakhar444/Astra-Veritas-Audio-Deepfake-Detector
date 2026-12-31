"""
ASTRA PROTOCOL :: SYSTEM DIAGNOSTICS [v1.0]
MODULE: PRE-FLIGHT INTEGRITY CHECK
TARGET: FILES, LIBRARIES, WEIGHTS, LOGIC
STATUS: AUTOMATED SCAN
"""
import os
import sys
import importlib.util
import time

# FORCE UTF-8
sys.stdout.reconfigure(encoding='utf-8')

class AstraDiagnostics:
    def __init__(self):
        self.root_dir = os.getcwd()
        self.required_files = [
            "astra_accelerator.cpp",
            "astra_cortex.py",
            "astra_gatekeeper.py",
            "astra_horizon.py",
            "astra_neural.py",
            "astra_red_team.py",
            "ledger_secure.py",
            "veritas_v50.py"
        ]
        self.required_folders = [
            "TRAINING_REAL",
            "TRAINING_FAKE",
            "RED_TEAM_ATTACKS"
        ]
        self.required_libs = [
            "torch", "torchaudio", "torchvision", 
            "librosa", "numpy", "scipy", "soundfile", 
            "streamlit", "pandas", "plotly"
        ]
        self.status = "GREEN"

    def _log(self, msg, status="INFO"):
        """ ASTRA STANDARD LOGGING """
        if status == "OK": 
            print(f"  [PASS] {msg}")
        elif status == "FAIL": 
            print(f"  [FAIL] {msg}")
            self.status = "RED"
        elif status == "WARN":
            print(f"  [WARN] {msg}")
            if self.status != "RED": self.status = "YELLOW"
        else:
            print(f"  [*] {msg}")

    def scan_files(self):
        print(f"\n[*] SCANNING FILESYSTEM INTEGRITY...")
        for file in self.required_files:
            if os.path.exists(file):
                self._log(f"Found Core Module: {file}", "OK")
            else:
                self._log(f"MISSING CRITICAL FILE: {file}", "FAIL")

    def scan_folders(self):
        print(f"\n[*] SCANNING TRAINING INFRASTRUCTURE...")
        for folder in self.required_folders:
            if os.path.exists(folder):
                count = len(os.listdir(folder))
                self._log(f"Found Bunker: {folder} ({count} items)", "OK")
                if count == 0 and folder != "RED_TEAM_ATTACKS":
                    self._log(f"  -> WARNING: {folder} is empty. Training will fail.", "WARN")
            else:
                try:
                    os.makedirs(folder)
                    self._log(f"Created Missing Bunker: {folder}", "OK")
                except:
                    self._log(f"FAILED TO CREATE: {folder}", "FAIL")

    def scan_weights(self):
        print(f"\n[*] SCANNING NEURAL SYNAPSES...")
        weights_path = "astra_weights.pth"
        if os.path.exists(weights_path):
            size_mb = os.path.getsize(weights_path) / (1024 * 1024)
            self._log(f"Neural Weights Detected: {weights_path} ({size_mb:.2f} MB)", "OK")
            if size_mb < 10:
                self._log(f"  -> WARNING: Weights file seems too small (<10MB). Is it empty?", "WARN")
        else:
            self._log(f"MISSING WEIGHTS: {weights_path}", "FAIL")
            self._log("  -> SYSTEM IS LOBOTOMIZED. COPY 'astra_weights.pth' TO ROOT IMMEDIATELY.", "FAIL")

    def scan_libraries(self):
        print(f"\n[*] SCANNING PYTHON DEPENDENCIES...")
        for lib in self.required_libs:
            if importlib.util.find_spec(lib) is not None:
                self._log(f"Library Active: {lib}", "OK")
            else:
                self._log(f"MISSING LIBRARY: {lib}", "FAIL")
                self._log(f"  -> Run: pip install {lib}", "FAIL")

    def test_imports(self):
        print(f"\n[*] TESTING LOGIC GATES (IMPORT CHECK)...")
        
        # 1. LEDGER
        try:
            from ledger_secure import AstraLedger
            ledger = AstraLedger()
            self._log("Ledger System: ONLINE", "OK")
        except Exception as e:
            self._log(f"Ledger System: OFFLINE ({str(e)})", "FAIL")

        # 2. VERITAS (PHYSICS)
        try:
            from veritas_v50 import AudioForensicsEngine
            engine = AudioForensicsEngine()
            self._log("Veritas Physics Engine: ONLINE", "OK")
        except Exception as e:
            self._log(f"Veritas Engine: OFFLINE ({str(e)})", "FAIL")

        # 3. NEURAL (AI)
        try:
            from astra_neural import NeuralJudge
            judge = NeuralJudge()
            self._log("Neural Sentinel: ONLINE", "OK")
        except Exception as e:
            self._log(f"Neural Sentinel: OFFLINE ({str(e)})", "FAIL")

        # 4. RED TEAM
        try:
            from astra_red_team import AstraRedTeam
            rt = AstraRedTeam()
            self._log("Red Team Module: ONLINE", "OK")
        except Exception as e:
            self._log(f"Red Team Module: OFFLINE ({str(e)})", "FAIL")

    def run_diagnostics(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        print("="*60)
        print("  ASTRA PROTOCOL :: SYSTEM DIAGNOSTICS")
        print("="*60)
        
        self.scan_files()
        self.scan_folders()
        self.scan_libraries()
        self.scan_weights()
        self.test_imports()
        
        print("\n" + "="*60)
        if self.status == "GREEN":
            print("  SYSTEM STATUS: [[ OPERATIONAL ]]")
            print("  READY FOR DEPLOYMENT.")
            print("  COMMAND: python astra_horizon.py")
        elif self.status == "YELLOW":
            print("  SYSTEM STATUS: [[ DEGRADED ]]")
            print("  WARNINGS DETECTED. REVIEW LOGS ABOVE.")
        else:
            print("  SYSTEM STATUS: [[ CRITICAL FAILURE ]]")
            print("  DO NOT DEPLOY. FIX MISSING COMPONENTS.")
        print("="*60)

if __name__ == "__main__":
    diag = AstraDiagnostics()
    diag.run_diagnostics()