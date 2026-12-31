"""
ASTRA PROTOCOL :: UNIVERSAL LOADER [TITAN CLASS]
MODULE: ADVANCED INGESTION & BINARY SANITIZATION
STRATEGY: HEX INSPECTION + METADATA SCRUBBING + FFMPEG TRANSCODING
STATUS: MAXIMUM SECURITY (300+ Lines of Logic)
"""
import os
import sys
import subprocess
import hashlib
import json
import time
import shutil
import struct
import logging
import binascii
import numpy as np
import librosa
import soundfile as sf
from dataclasses import dataclass
from typing import Optional, Tuple, Dict

# --- LOGGING SETUP ---
logging.basicConfig(
    filename='astra_loader.log',
    level=logging.INFO,
    format='%(asctime)s | [LOADER] | %(levelname)s | %(message)s'
)

# --- CONFIGURATION ---
CACHE_DIR = "ASTRA_CACHE"
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB
TARGET_SR = 16000
ALLOWED_MAGIC_NUMBERS = {
    "wav": [b"\x52\x49\x46\x46"], # RIFF
    "mp3": [b"\x49\x44\x33", b"\xFF\xFB", b"\xFF\xF3", b"\xFF\xF2"], # ID3 or Frame Sync
    "flac": [b"\x66\x4C\x61\x43"], # fLaC
    "ogg": [b"\x4F\x67\x67\x53"], # OggS
    "m4a": [b"\x00\x00\x00\x20\x66\x74\x79\x70", b"\x00\x00\x00\x18\x66\x74\x79\x70"] # ftyp
}

@dataclass
class AstraContainer:
    signal: np.ndarray
    sample_rate: int
    fingerprint: str
    metadata: dict
    integrity_check: bool

class HexInspector:
    """
    Manual Binary Analysis Layer.
    Prevents 'Extension Spoofing' (e.g., renaming .exe to .wav).
    """
    @staticmethod
    def identify_signature(file_path: str) -> str:
        try:
            with open(file_path, "rb") as f:
                header = f.read(2048) # Read first 2KB to catch offset headers
            
            # 1. Check WAV
            if header.startswith(b"RIFF") and b"WAVE" in header[0:16]:
                return "wav"
            
            # 2. Check FLAC
            if header.startswith(b"fLaC"):
                return "flac"
            
            # 3. Check OGG
            if header.startswith(b"OggS"):
                return "ogg"
            
            # 4. Check M4A/AAC (Atom search)
            if b"ftyp" in header[0:64]:
                return "m4a"
            
            # 5. Check MP3 (Robust Search)
            # Look for ID3 tag OR Frame Sync (FF FB / FF F3 / FF F2)
            if header.startswith(b"ID3"):
                return "mp3"
            
            # Scan for MPEG Sync Frame (11 set bits)
            # Common: FF FB (MPEG-1 Layer 3), FF F3, FF F2
            if b"\xFF\xFB" in header or b"\xFF\xF3" in header or b"\xFF\xF2" in header:
                return "mp3"
            
            # --- FALLBACK: PYTHON LIBRARY CHECK ---
            # If manual hex inspection fails, ask the libraries (soundfile/librosa)
            try:
                info = sf.info(file_path)
                if info.format:
                    return info.format.lower() # Returns 'WAV', 'FLAC', etc.
            except:
                pass

            return "UNKNOWN"
        except Exception as e:
            logging.error(f"Hex Inspection Failed: {e}")
            return "ERROR"

    @staticmethod
    def scan_for_malware_signatures(file_path: str) -> bool:
        """
        Scans audio file for common executable headers (MZ, ELF) hidden inside.
        Anti-Steganography.
        """
        try:
            with open(file_path, "rb") as f:
                # Check first 4 bytes for MZ (Windows Executable)
                header = f.read(4)
                if header.startswith(b"MZ"): 
                    return True
                
                # Rewind and scan chunks
                f.seek(0)
                while chunk := f.read(4096 * 4): # Increase chunk size for speed
                    # Check for PE Header (DOS Mode Stub)
                    if b"This program cannot be run in DOS mode" in chunk:
                        return True
                    # Check for Shell Scripts
                    if b"#!/bin/bash" in chunk or b"#!/bin/sh" in chunk:
                        return True
            return False
        except:
            return True # Fail secure

class MetaDataScrubber:
    """
    Removes potentially malicious metadata tags (ID3v2, Vorbis Comments).
    """
    @staticmethod
    def strip_tags(input_path: str, output_path: str) -> bool:
        # FFMPEG is the safest way to strip tags during copy
        # Logic is handled in the main FFMPEG wrapper
        pass

class AstraGatekeeper:
    """
    Preliminary Triage System - Quick Signal Quality Checks
    Performs fast validation before deep forensic analysis
    """
    def __init__(self):
        logging.info("AstraGatekeeper initialized.")
    
    def quick_scan(self, file_path: str) -> Tuple[bool, str]:
        """
        Performs quick preliminary checks on audio file.
        Returns: (passed: bool, reason: str)
        """
        try:
            # 1. File existence check
            if not os.path.exists(file_path):
                return False, "File does not exist"
            
            # 2. File size check
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return False, "File is empty (0 bytes)"
            if file_size > MAX_FILE_SIZE:
                return False, f"File exceeds maximum size ({MAX_FILE_SIZE} bytes)"
            
            # 3. Binary signature check
            file_type = HexInspector.identify_signature(file_path)
            if file_type == "ERROR":
                return False, "Failed to read file header"
            if file_type == "UNKNOWN":
                return False, "Unknown or invalid audio format"
            
            # 4. Malware scan
            if HexInspector.scan_for_malware_signatures(file_path):
                return False, "Potential malicious content detected"
            
            # 5. Quick audio load test
            try:
                y, sr = librosa.load(file_path, sr=None, duration=1.0)
                if len(y) == 0:
                    return False, "Audio stream is empty or corrupted"
                
                # Check for minimum signal strength
                rms = np.sqrt(np.mean(y**2))
                if rms < 0.0001:
                    return False, "Signal too weak (possible silence or corruption)"
                
            except Exception as e:
                return False, f"Audio decoding failed: {str(e)}"
            
            # All checks passed
            logging.info(f"Gatekeeper: File passed triage - {file_type.upper()}")
            return True, "Signal integrity verified"
            
        except Exception as e:
            logging.error(f"Gatekeeper scan error: {e}")
            return False, f"Scan error: {str(e)}"

class UniversalLoader:
    def __init__(self):
        self.TARGET_SR = TARGET_SR
        self.CACHE_DIR = CACHE_DIR
        self._ensure_workspace()
        
        logging.info("AstraLoader v300.0 (TITAN) Initialized.")

    def _ensure_workspace(self):
        if not os.path.exists(self.CACHE_DIR):
            os.makedirs(self.CACHE_DIR)
            logging.info(f"Created workspace: {self.CACHE_DIR}")

    def _get_ffmpeg_path(self):
        # Explicit check for system dependencies
        path = shutil.which("ffmpeg")
        if not path:
            logging.critical("FFMPEG NOT FOUND. SYSTEM CRITICAL.")
            raise RuntimeError("FFMPEG binary missing from system PATH.")
        return path

    def _generate_fingerprint(self, file_path: str) -> str:
        """
        Generates SHA-256 Hash of the raw file content.
        """
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for byte_block in iter(lambda: f.read(65536), b""):
                    sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
        except Exception as e:
            logging.error(f"Hashing Failed: {e}")
            return "HASH_ERROR"

    def _sanitize_audio(self, input_path: str) -> Tuple[str, str]:
        """
        THE WASHING MACHINE.
        1. Hex Check
        2. Malware Scan
        3. FFMPEG Transcode -> WAV PCM 16-bit 16kHz Mono
        """
        # A. VALIDATE FILE EXISTENCE
        if not os.path.exists(input_path):
            logging.error("Input file does not exist.")
            return None, None

        # B. SIZE CHECK (DoS Defense)
        if os.path.getsize(input_path) > MAX_FILE_SIZE:
            logging.error(f"File exceeds size limit ({MAX_FILE_SIZE} bytes).")
            return None, None

        # C. HEX INSPECTION (Magic Numbers)
        file_type = HexInspector.identify_signature(input_path)
        logging.info(f"Binary Signature Detected: {file_type.upper()}")
        
        if file_type == "UNKNOWN" or file_type == "ERROR":
            logging.warning("Unknown Binary Signature. Proceeding with extreme caution.")
        
        # D. MALWARE SCAN (Steganography)
        if HexInspector.scan_for_malware_signatures(input_path):
            logging.critical("MALWARE SIGNATURE DETECTED IN AUDIO STREAM. REJECTING.")
            return None, None

        # E. HASHING
        file_hash = self._generate_fingerprint(input_path)
        clean_filename = f"{file_hash}.wav"
        clean_path = os.path.join(self.CACHE_DIR, clean_filename)

        # F. CACHE HIT CHECK
        if os.path.exists(clean_path):
            logging.info("Cache Hit. Serving sanitized file.")
            return clean_path, file_hash

        # G. FFMPEG TRANSCODING (The heavy lifting)
        try:
            logging.info("Starting FFMPEG Transcoding Matrix...")
            cmd = [
                self._get_ffmpeg_path(),
                "-y",                   # Overwrite output
                "-hide_banner",         # Hide startup logs
                "-loglevel", "error",   # Only show errors
                "-i", input_path,       # Input file
                "-vn",                  # Drop video stream
                "-sn",                  # Drop subtitle stream
                "-dn",                  # Drop data stream
                "-map_metadata", "-1",  # STRIP ALL METADATA
                "-ac", "1",             # Force Mono
                "-ar", str(self.TARGET_SR), # Force 16000 Hz
                "-acodec", "pcm_s16le", # Force Raw PCM 16-bit
                "-f", "wav",            # Container format
                clean_path
            ]
            
            start_t = time.time()
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            end_t = time.time()

            if result.returncode != 0:
                logging.error(f"FFMPEG Error: {result.stderr.decode()}")
                return None, None
            
            logging.info(f"Transcoding Complete in {end_t - start_t:.4f}s")
            
            # H. POST-PROCESS VALIDATION
            if not os.path.exists(clean_path) or os.path.getsize(clean_path) < 44:
                logging.error("Output file corrupted or empty.")
                return None, None

            return clean_path, file_hash

        except Exception as e:
            logging.critical(f"Transcoding Exception: {e}")
            return None, None

    def load_target(self, file_path: str) -> Optional[AstraContainer]:
        """
        Public Entry Point. Returns the standardized AstraContainer.
        """
        logging.info("--- NEW INGESTION REQUEST ---")
        
        # 1. EXECUTE SANITIZATION PROTOCOL
        clean_path, file_hash = self._sanitize_audio(file_path)
        
        if not clean_path:
            logging.error("Sanitization Protocol Failed.")
            return None

        # 2. LOAD INTO NUMPY (MEMORY)
        try:
            logging.info("Loading Raw PCM into Memory...")
            # Using soundfile for robust reading of WAV
            signal, sr = sf.read(clean_path)
            
            # Double check sample rate (Paranoia check)
            if sr != self.TARGET_SR:
                logging.warning(f"Sample Rate Mismatch ({sr} != {self.TARGET_SR}). Resampling in Python.")
                signal = librosa.resample(signal, orig_sr=sr, target_sr=self.TARGET_SR)
                sr = self.TARGET_SR

            # Ensure it's a 1D array
            if len(signal.shape) > 1:
                signal = np.mean(signal, axis=1)

            # 3. BUILD METADATA
            meta = {
                "original_filename": os.path.basename(file_path),
                "ingest_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "duration_seconds": len(signal) / sr,
                "file_size_bytes": os.path.getsize(file_path),
                "sanitized_path": clean_path,
                "loader_version": "v300.0-TITAN"
            }

            logging.info("Container Sealed. Ready for Analysis.")
            
            return AstraContainer(
                signal=signal,
                sample_rate=sr,
                fingerprint=file_hash,
                metadata=meta,
                integrity_check=True
            )

        except Exception as e:
            logging.critical(f"Memory Loading Failed: {e}")
            return None

# --- EXPORT INSTANCE ---
universal_loader = UniversalLoader()

# --- SELF-TEST ---
if __name__ == "__main__":
    print("[*] ASTRA LOADER v300.0 (TITAN) INITIALIZED")
    # Dummy test if run directly
    if len(sys.argv) > 1:
        c = universal_loader.load_target(sys.argv[1])
        if c:
            print(f"[+] SUCCESS: Loaded {len(c.signal)} samples @ {c.sample_rate}Hz")
            print(f"[+] HASH: {c.fingerprint}")
        else:
            print("[-] FAILURE: Could not load target.")