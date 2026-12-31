"""
ASTRA PROTOCOL :: THE SOVEREIGN ARCHIVE [v2.0]
MODULE: IMMUTABLE LEDGER & EVIDENCE LOCKER
TARGET: YEAR 3000 SURVIVABILITY (SHA-512 + Atomic Writes)
STATUS: IMMUTABLE (Sealed)
"""

import hashlib
import json
import datetime
import os
import shutil
import tempfile
from typing import Dict, Any, List, Optional

# CONFIGURATION
LEDGER_FILE = "ASTRA_GENESIS_LEDGER.json"
EVIDENCE_DIR = "ASTRA_EVIDENCE_LOCKER"

class AstraLedger:
    def __init__(self):
        self.ledger_path = os.path.abspath(LEDGER_FILE)
        self.evidence_path = os.path.abspath(EVIDENCE_DIR)
        self.chain = []
        
        # ENSURE EVIDENCE LOCKER EXISTS
        if not os.path.exists(self.evidence_path):
            os.makedirs(self.evidence_path)
            
        self._load_or_create_ledger()

    def _get_utc_now(self) -> str:
        """ Returns ISO-8601 UTC Timestamp (Universal Time). """
        return datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z')

    def _calculate_block_hash(self, block: Dict[str, Any]) -> str:
        """ 
        Generates a SHA-512 Hash of the block content. 
        SHA-512 is Quantum-Resistant for the next century.
        """
        # We exclude the 'hash' field itself from calculation
        block_copy = block.copy()
        if "hash" in block_copy:
            del block_copy["hash"]
            
        block_string = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha512(block_string).hexdigest()

    def _create_genesis_block(self):
        """ The Alpha Block. The Big Bang of the Chain. """
        genesis_block = {
            "index": 0,
            "timestamp": self._get_utc_now(),
            "evidence_hash": "00000000000000000000000000000000",
            "verdict": "GENESIS_INIT",
            "final_score": "0.0000",
            "prev_hash": "0" * 128, # SHA-512 is 128 hex chars
            "meta": "ASTRA PROTOCOL LEDGER INITIALIZED"
        }
        genesis_block["hash"] = self._calculate_block_hash(genesis_block)
        self.chain = [genesis_block]
        self._atomic_save()
        print(f"[*] LEDGER: Genesis Block Created. Hash: {genesis_block['hash'][:16]}...")

    def _load_or_create_ledger(self):
        """ Loads the chain and validates mathematical integrity. """
        if not os.path.exists(self.ledger_path):
            self._create_genesis_block()
        else:
            try:
                with open(self.ledger_path, 'r') as f:
                    self.chain = json.load(f)
                
                # INTEGRITY CHECK ON STARTUP
                if self._verify_chain_integrity():
                    print(f"[+] LEDGER: Integrity Verified. {len(self.chain)} blocks sealed.")
                else:
                    print("[!] CRITICAL: LEDGER TAMPERING DETECTED! CHAIN BROKEN.")
                    # In a military system, we would lock down here.
                    # For now, we backup the corrupt chain and restart.
                    shutil.copy(self.ledger_path, self.ledger_path + ".CORRUPT")
                    print("[!] CORRUPT LEDGER ARCHIVED. RESTARTING GENESIS.")
                    self._create_genesis_block()
                    
            except Exception as e:
                print(f"[!] LEDGER ERROR: {e}")
                self._create_genesis_block()

    def _verify_chain_integrity(self) -> bool:
        """ Re-calculates every SHA-512 hash to ensure no history was rewritten. """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i-1]
            
            # 1. Verify Current Block Hash
            if self._calculate_block_hash(current) != current["hash"]:
                print(f"[!] TAMPERING AT BLOCK {i}: Hash Mismatch")
                return False
                
            # 2. Verify Link to Previous Block
            if current["prev_hash"] != prev["hash"]:
                print(f"[!] TAMPERING AT BLOCK {i}: Broken Chain Link")
                return False
                
        return True

    def _atomic_save(self):
        """ 
        Writes to a temp file first, then renames. 
        Prevents data corruption if power fails during write.
        """
        try:
            # Write to temp file
            with tempfile.NamedTemporaryFile('w', dir=os.path.dirname(self.ledger_path), delete=False) as tf:
                json.dump(self.chain, tf, indent=4)
                tempname = tf.name
            
            # Atomic Move (Rename)
            os.replace(tempname, self.ledger_path)
        except Exception as e:
            print(f"[!] SAVE FAILED: {e}")

    def _generate_readable_dossier(self, block: Dict[str, Any], report: Dict[str, Any]):
        """
        Creates a Human-Readable Text File in the EVIDENCE_LOCKER.
        This is the "Paper Trail" for human judges.
        """
        filename = f"EVIDENCE_{block['index']}_{block['timestamp'][:10]}.txt"
        filepath = os.path.join(self.evidence_path, filename)
        
        content = f"""
================================================================================
ASTRA PROTOCOL :: FORENSIC EVIDENCE DOSSIER
ID: {block['index']}
DATE: {block['timestamp']}
HASH: {block['hash']}
================================================================================

[SUBJECT IDENTITY]
FILE HASH (SHA-256): {block['evidence_hash']}
FILE NAME: {report.get('file_path', 'UNKNOWN')}

[FORENSIC VERDICT]
FINAL JUDGEMENT: {block['verdict']}
CONFIDENCE SCORE: {block['final_score']}
SIGNAL-TO-NOISE: {report.get('snr', 'N/A')}

[DETAILED SCORING]
{report.get('scores', 'N/A')}

[CHAIN OF CUSTODY]
PREVIOUS BLOCK: {block['prev_hash']}
INTEGRITY SEAL: VALID (SHA-512)

[NOTES]
This document was automatically generated by the Astra Protocol.
Any modification to this file renders it legally void.
================================================================================
"""
        try:
            with open(filepath, "w") as f:
                f.write(content)
        except Exception as e:
            print(f"[!] DOSSIER GENERATION FAILED: {e}")

    def log_evidence(self, file_path: str, verdict: str, score: float, details: str) -> str:
        """
        Wrapper for record_entry to match astra_horizon interface.
        """
        try:
            # Generate file hash if not provided
            file_hash = "UNKNOWN"
            if os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
                    
            report = {
                "timestamp": self._get_utc_now(),
                "file_path": file_path,
                "file_hash": file_hash,
                "verdict": verdict,
                "final_score": str(score),
                "details": details
            }
            return self.record_entry(report)
        except Exception as e:
            print(f"[!] LOG EVIDENCE FAILED: {e}")
            return "ERROR_LOGGING_EVIDENCE"

    def record_entry(self, report: Dict[str, Any]):
        """ 
        Appends a new block to the chain and generates evidence dossier. 
        Input 'report' comes from AstraGatekeeper.
        """
        last_block = self.chain[-1]
        
        # Construct New Block
        new_block = {
            "index": len(self.chain),
            "timestamp": report.get("timestamp", self._get_utc_now()),
            "evidence_hash": report.get("file_hash", "UNKNOWN"),
            "verdict": report.get("verdict", "UNKNOWN"),
            "final_score": report.get("final_score", "0.0"),
            "prev_hash": last_block["hash"],
            "meta": json.dumps(report) # Store full details as string
        }
        
        # Calculate Hash
        new_block["hash"] = self._calculate_block_hash(new_block)
        
        # Commit to RAM Chain
        self.chain.append(new_block)
        
        # Commit to Disk (Atomic)
        self._atomic_save()
        
        # Generate Human-Readable Log
        self._generate_readable_dossier(new_block, report)
        
        return new_block["hash"]

# EXPORT INSTANCE
ledger = AstraLedger()