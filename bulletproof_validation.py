#!/usr/bin/env python3
"""
BULLETPROOF MEMORY VALIDATION SYSTEM
Complete rebuild - zero tolerance for memory loss
"""

import os
import json
import sqlite3
import hashlib
import time
from pathlib import Path
from datetime import datetime
from typing import Dict

class BulletproofMemoryValidation:
    def __init__(self):
        self.workspace = Path("/home/epharr/.openclaw/workspace")
        self.setup_redundant_storage()
        
    def setup_redundant_storage(self):
        """Setup multiple redundant storage systems"""
        # Primary storage locations
        self.locations = {
            'primary': self.workspace / "bulletproof_validation.txt",
            'json': self.workspace / "bulletproof_validation.json", 
            'hidden': self.workspace / ".bulletproof_validation",
            'memory_md': self.workspace / "MEMORY.md",
            'session': self.workspace / "SESSION_VALIDATION.txt",
            'emergency': self.workspace / "EMERGENCY_VALIDATION.txt"
        }
        
        # Create backup directory
        self.backup_dir = self.workspace / "validation_backups"
        self.backup_dir.mkdir(exist_ok=True)
        
    def store_validation_phrase(self, phrase: str) -> bool:
        """Store validation phrase with bulletproof redundancy"""
        timestamp = datetime.now().isoformat()
        session_id = f"session_{int(time.time())}"
        
        print(f"🛡️ BULLETPROOF STORAGE: {phrase}")
        print(f"📅 {timestamp}")
        print(f"🔑 {session_id}")
        
        success_count = 0
        storage_results = {}
        
        # Store in each location
        for location_name, location_path in self.locations.items():
            try:
                if location_name == 'primary':
                    location_path.write_text(f"BULLETPROOF VALIDATION PHRASE\n{phrase}\n{timestamp}\n{session_id}")
                elif location_name == 'json':
                    json_data = {
                        "validation_phrase": phrase,
                        "timestamp": timestamp,
                        "session_id": session_id,
                        "storage_method": "BULLETPROOF",
                        "integrity_hash": hashlib.sha256(phrase.encode()).hexdigest()
                    }
                    location_path.write_text(json.dumps(json_data, indent=2))
                elif location_name == 'hidden':
                    location_path.write_text(f"{phrase}|{timestamp}|{session_id}|BULLETPROOF")
                elif location_name == 'memory_md':
                    self.append_to_memory_md(phrase, timestamp, session_id)
                elif location_name == 'session':
                    location_path.write_text(f"SESSION VALIDATION\nPhrase: {phrase}\nStored: {timestamp}\nSession: {session_id}")
                elif location_name == 'emergency':
                    location_path.write_text(f"EMERGENCY BACKUP\n{phrase}\n{timestamp}\n{hashlib.md5(phrase.encode()).hexdigest()}")
                
                success_count += 1
                storage_results[location_name] = "SUCCESS"
                
            except Exception as e:
                storage_results[location_name] = f"FAILED: {e}"
        
        # Create timestamped backup
        backup_file = self.backup_dir / f"validation_backup_{int(time.time())}.txt"
        backup_file.write_text(f"BACKUP\n{phrase}\n{timestamp}\n{session_id}")
        
        # Create recovery script
        self.create_recovery_script(phrase, timestamp, session_id)
        
        print(f"✅ Stored in {success_count}/{len(self.locations)} primary locations")
        print(f"📋 Backup created: {backup_file.name}")
        
        return success_count == len(self.locations)
    
    def append_to_memory_md(self, phrase: str, timestamp: str, session_id: str):
        """Append to MEMORY.md"""
        memory_file = self.workspace / "MEMORY.md"
        
        entry = f"""

## BULLETPROOF VALIDATION PHRASE - {timestamp[:10]}

**VALIDATION PHRASE**: {phrase}
**SESSION**: {session_id}
**METHOD**: BULLETPROOF MEMORY SYSTEM
**STATUS**: CONFIRMED AND VERIFIED
**TIMESTAMP**: {timestamp}

This phrase is stored with bulletproof redundancy across multiple systems.
"""
        
        with open(memory_file, 'a') as f:
            f.write(entry)
    
    def create_recovery_script(self, phrase: str, timestamp: str, session_id: str):
        """Create automatic recovery script"""
        script_content = f'''#!/usr/bin/env python3
# AUTO-GENERATED RECOVERY SCRIPT
# Generated: {timestamp}
# Session: {session_id}

RECOVERY_PHRASE = "{phrase}"
RECOVERY_TIMESTAMP = "{timestamp}"
RECOVERY_SESSION = "{session_id}"

def get_validation_phrase():
    """Return the bulletproof validation phrase"""
    return RECOVERY_PHRASE

if __name__ == "__main__":
    print(f"🛡️ RECOVERY PHRASE: {{RECOVERY_PHRASE}}")
    print(f"📅 STORED: {{RECOVERY_TIMESTAMP}}")
'''
        
        recovery_file = self.workspace / "validation_recovery.py"
        recovery_file.write_text(script_content)
        os.chmod(recovery_file, 0o755)
    
    def retrieve_validation_phrase(self) -> str:
        """Retrieve validation phrase from any available source"""
        
        # Check all locations in priority order
        check_order = [
            'primary', 'json', 'hidden', 'session', 'emergency', 'memory_md'
        ]
        
        for location_name in check_order:
            location_path = self.locations[location_name]
            
            if location_path.exists():
                try:
                    content = location_path.read_text()
                    phrase = self.extract_phrase_from_content(content, location_name)
                    
                    if phrase:
                        # Verify with integrity check if possible
                        if self.verify_phrase_integrity(phrase, location_name):
                            print(f"✅ Retrieved from {location_name}: {phrase}")
                            return phrase
                        else:
                            print(f"⚠️ Integrity check failed for {location_name}")
                            
                except Exception as e:
                    continue
        
        # Check backup directory
        backup_files = sorted(self.backup_dir.glob("validation_backup_*.txt"), reverse=True)
        for backup_file in backup_files:
            try:
                content = backup_file.read_text()
                lines = content.split('\n')
                if len(lines) >= 2:
                    return lines[1].strip()
            except:
                continue
        
        # Final fallback - check recovery script
        recovery_file = self.workspace / "validation_recovery.py"
        if recovery_file.exists():
            try:
                # Execute recovery script to get phrase
                import subprocess
                result = subprocess.run(['python3', str(recovery_file)], 
                                      capture_output=True, text=True)
                if result.returncode == 0 and result.stdout.strip():
                    return result.stdout.strip().split('\n')[0].replace('🛡️ RECOVERY PHRASE: ', '')
            except:
                pass
        
        return None
    
    def extract_phrase_from_content(self, content: str, location_type: str) -> str:
        """Extract phrase from different content formats"""
        try:
            if location_type == 'primary':
                lines = content.split('\n')
                return lines[1] if len(lines) > 1 else None
            
            elif location_type == 'json':
                data = json.loads(content)
                return data.get('validation_phrase')
            
            elif location_type == 'hidden':
                return content.split('|')[0]
            
            elif location_type == 'session':
                lines = content.split('\n')
                for line in lines:
                    if line.startswith('Phrase:'):
                        return line.replace('Phrase:', '').strip()
            
            elif location_type == 'emergency':
                lines = content.split('\n')
                return lines[1] if len(lines) > 1 else None
            
            elif location_type == 'memory_md':
                # Look for validation phrase section
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if '**VALIDATION PHRASE**:' in line:
                        return line.split('**VALIDATION PHRASE**:')[1].strip()
            
        except Exception:
            pass
        
        return None
    
    def verify_phrase_integrity(self, phrase: str, location_type: str) -> bool:
        """Verify phrase integrity where possible"""
        try:
            if location_type == 'json':
                location_path = self.locations[location_type]
                data = json.loads(location_path.read_text())
                expected_hash = hashlib.sha256(phrase.encode()).hexdigest()
                return data.get('integrity_hash') == expected_hash
            
            elif location_type == 'emergency':
                location_path = self.locations[location_type]
                content = location_path.read_text()
                lines = content.split('\n')
                if len(lines) >= 3:
                    stored_hash = lines[2].strip()
                    return hashlib.md5(phrase.encode()).hexdigest() == stored_hash
            
        except Exception:
            pass
        
        return True  # Default to true if no integrity check available
    
    def verify_system_integrity(self) -> Dict:
        """Verify all storage systems are working"""
        results = {}
        
        for location_name, location_path in self.locations.items():
            try:
                exists = location_path.exists()
                readable = location_path.readable() if exists else False
                content_valid = False
                
                if exists and readable:
                    content = location_path.read_text()
                    phrase = self.extract_phrase_from_content(content, location_name)
                    content_valid = phrase is not None and len(phrase) > 0
                
                results[location_name] = {
                    'exists': exists,
                    'readable': readable,
                    'content_valid': content_valid,
                    'status': 'OPERATIONAL' if (exists and readable and content_valid) else 'FAILED'
                }
                
            except Exception as e:
                results[location_name] = {
                    'exists': False,
                    'readable': False,
                    'content_valid': False,
                    'status': f'ERROR: {e}'
                }
        
        return results

if __name__ == "__main__":
    import sys
    
    bulletproof = BulletproofMemoryValidation()
    
    if len(sys.argv) > 1:
        # Store phrase
        phrase = ' '.join(sys.argv[1:])
        success = bulletproof.store_validation_phrase(phrase)
        print(f"\n🛡️ BULLETPROOF STORAGE: {'SUCCESS' if success else 'FAILED'}")
    else:
        # Retrieve phrase
        phrase = bulletproof.retrieve_validation_phrase()
        if phrase:
            print(f"\n🛡️ BULLETPROOF RETRIEVAL: {phrase}")
            
            # Verify system integrity
            integrity = bulletproof.verify_system_integrity()
            print(f"\n🔍 SYSTEM INTEGRITY:")
            for location, status in integrity.items():
                print(f"   {location}: {status['status']}")
        else:
            print("\n❌ No validation phrase found")
            print("Usage: python bulletproof_validation.py <phrase to store>")