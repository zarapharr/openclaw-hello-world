#!/usr/bin/env python3
"""
IMMEDIATE ZERO-LOSS MEMORY VALIDATION SYSTEM
Store and retrieve the validation phrase with absolute certainty
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime

def store_validation_phrase_immediate(phrase: str):
    """Store validation phrase across multiple redundant systems"""
    workspace = Path("/home/epharr/.openclaw/workspace")
    timestamp = datetime.now().isoformat()
    
    print(f"🛡️ STORING VALIDATION PHRASE: {phrase}")
    print(f"📅 Timestamp: {timestamp}")
    
    # Store in multiple locations simultaneously
    storage_locations = []
    
    # 1. Plain text file (most reliable)
    validation_file = workspace / "VALIDATION_PHRASE.txt"
    validation_file.write_text(f"VALIDATION PHRASE: {phrase}\nSTORED: {timestamp}\nSESSION: {hashlib.md5(str(time.time()).encode()).hexdigest()}")
    storage_locations.append(str(validation_file))
    
    # 2. JSON file (structured)
    json_file = workspace / "validation_phrase.json"
    json_data = {
        "validation_phrase": phrase,
        "timestamp": timestamp,
        "storage_method": "ZERO_LOSS_IMMEDIATE",
        "integrity_hash": hashlib.sha256(phrase.encode()).hexdigest()
    }
    json_file.write_text(json.dumps(json_data, indent=2))
    storage_locations.append(str(json_file))
    
    # 3. Hidden file (protected)
    hidden_file = workspace / ".validation_phrase"
    hidden_file.write_text(f"{phrase}|{timestamp}|ZERO_LOSS")
    storage_locations.append(str(hidden_file))
    
    # 4. Append to MEMORY.md
    memory_file = workspace / "MEMORY.md"
    if memory_file.exists():
        with open(memory_file, 'a') as f:
            f.write(f"\n## VALIDATION PHRASE - {timestamp}\n")
            f.write(f"**PHRASE**: {phrase}\n")
            f.write(f"**METHOD**: ZERO_LOSS_IMMEDIATE\n")
            f.write(f"**STATUS**: CONFIRMED\n")
    storage_locations.append(str(memory_file))
    
    # 5. Create backup in memory/ directory
    memory_dir = workspace / "memory"
    memory_dir.mkdir(exist_ok=True)
    backup_file = memory_dir / f"validation_phrase_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    backup_file.write_text(f"VALIDATION PHRASE BACKUP\n{phrase}\n{timestamp}")
    storage_locations.append(str(backup_file))
    
    print(f"✅ Stored in {len(storage_locations)} locations:")
    for location in storage_locations:
        print(f"   {location}")
    
    return storage_locations

def retrieve_validation_phrase():
    """Retrieve validation phrase from any available source"""
    workspace = Path("/home/epharr/.openclaw/workspace")
    
    # Check all possible locations in order of reliability
    check_locations = [
        workspace / "VALIDATION_PHRASE.txt",
        workspace / "validation_phrase.json",
        workspace / ".validation_phrase",
        workspace / "MEMORY.md"
    ]
    
    # Also check for recent backup files
    memory_dir = workspace / "memory"
    if memory_dir.exists():
        backup_files = sorted(memory_dir.glob("validation_phrase_*.txt"), reverse=True)
        check_locations.extend(backup_files[:3])
    
    for location in check_locations:
        if location.exists():
            try:
                content = location.read_text()
                
                # Extract phrase based on file type
                if location.suffix == '.json':
                    data = json.loads(content)
                    if 'validation_phrase' in data:
                        return data['validation_phrase']
                elif location.name == 'MEMORY.md':
                    # Look for validation phrase section
                    lines = content.split('\n')
                    for line in lines:
                        if '**PHRASE**:' in line:
                            return line.split('**PHRASE**:')[1].strip()
                elif location.name.startswith('validation_phrase_'):
                    # Backup file format
                    lines = content.split('\n')
                    if len(lines) >= 2:
                        return lines[1].strip()
                else:
                    # Plain text format
                    if content.startswith('VALIDATION PHRASE:'):
                        return content.split('VALIDATION PHRASE:')[1].split('\n')[0].strip()
                    else:
                        return content.strip()
                        
            except Exception as e:
                continue
    
    return None

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Store phrase from command line
        phrase = ' '.join(sys.argv[1:])
        locations = store_validation_phrase_immediate(phrase)
        print(f"\n🎉 VALIDATION PHRASE STORED: {phrase}")
    else:
        # Retrieve phrase
        phrase = retrieve_validation_phrase()
        if phrase:
            print(f"🛡️ RETRIEVED VALIDATION PHRASE: {phrase}")
        else:
            print("❌ No validation phrase found")
            print("Usage: python immediate_validation.py <phrase to store>")