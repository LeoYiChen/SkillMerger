#!/usr/bin/env python3
"""
Quick fix for MATLAB syntax errors without running MATLAB
Version: 2.2.0.9 - Quick Fix (no MATLAB execution)
"""

import re
import os
import sys
from pathlib import Path
from typing import List, Dict, Tuple

class MatlabListingQuickFixer:
    def __init__(self, tex_file: str):
        self.tex_file = tex_file
        self.tex_dir = os.path.dirname(os.path.abspath(tex_file))
        
    def read_file(self) -> str:
        """Read TeX file with encoding detection"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1', 'gbk']
        
        for encoding in encodings:
            try:
                with open(self.tex_file, 'r', encoding=encoding) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeEncodeError):
                continue
                
        raise ValueError(f"Could not read {self.tex_file} with any encoding")
        
    def write_file(self, content: str):
        """Write content back to TeX file"""
        with open(self.tex_file, 'w', encoding='utf-8') as f:
            f.write(content)
            
    def extract_matlab_listings(self, content: str) -> List[Dict]:
        """Extract MATLAB listings from content (case-insensitive)"""
        pattern = r'\\begin\{lstlisting\}\[([^\]]*?)\](.*?)\\end\{lstlisting\}'
        matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
        
        listings = []
        for i, match in enumerate(matches, 1):
            options = match.group(1)
            code = match.group(2).strip()
            
            # Check if this is a MATLAB listing
            if 'language' in options.lower() and 'matlab' in options.lower():
                listings.append({
                    'number': i,
                    'code': code,
                    'options': options,
                    'start': match.start(),
                    'end': match.end(),
                    'full_match': match.group(0)
                })
            
        return listings
        
    def fix_common_syntax_errors(self, code: str) -> Tuple[str, List[str]]:
        """Fix common MATLAB syntax errors without running MATLAB"""
        fixes_applied = []
        fixed_code = code
        
        # Fix 1: Unmatched quotes (single quotes)
        # Count single quotes to check if matched
        single_quotes = fixed_code.count("'")
        if single_quotes % 2 != 0:
            # Find the unmatched quote and add closing quote
            lines = fixed_code.split('\n')
            for i, line in enumerate(lines):
                if line.count("'") % 2 != 0:
                    # This line has unmatched quote, add closing quote at end
                    lines[i] = line + "'"
                    fixes_applied.append(f"Line {i+1}: Added closing single quote")
                    break
            fixed_code = '\n'.join(lines)
        
        # Fix 2: Unmatched double quotes (if using double quotes)
        double_quotes = fixed_code.count('"')
        if double_quotes % 2 != 0:
            lines = fixed_code.split('\n')
            for i, line in enumerate(lines):
                if line.count('"') % 2 != 0:
                    lines[i] = line + '"'
                    fixes_applied.append(f"Line {i+1}: Added closing double quote")
                    break
            fixed_code = '\n'.join(lines)
        
        # Fix 3: Missing end statements for functions/if/for/while
        # (This is a heuristic check)
        open_blocks = len(re.findall(r'\b(function|if|for|while|switch|try)\b', fixed_code))
        close_blocks = len(re.findall(r'\bend\b', fixed_code))
        if open_blocks > close_blocks:
            # Add missing end at the end of the code
            fixed_code += '\n\n% Added missing end statement(s)\n'
            for _ in range(open_blocks - close_blocks):
                fixed_code += 'end\n'
            fixes_applied.append(f"Added {open_blocks - close_blocks} missing 'end' statement(s)")
        
        # Fix 4: Replace + with strcat for string concatenation (common mistake)
        # (MATLAB uses + for numbers, not strings)
        if re.search(r"'.*?'\s*\+\s*'.*?'", fixed_code) or re.search(r'".*?"\s*\+\s*".*?"', fixed_code):
            fixed_code = re.sub(r"('[^']+')\s*\+\s*('[^']+')", r"strcat(\1, \2)", fixed_code)
            fixed_code = re.sub(r'("[^"]+")\s*\+\s*("[^"]+")', r"strcat(\1, \2)", fixed_code)
            fixes_applied.append("Replaced + with strcat for string concatenation")
        
        return fixed_code, fixes_applied
        
    def process_all(self, dry_run: bool = False) -> bool:
        """Process all MATLAB listings - fix syntax without running MATLAB"""
        print(f"Processing {self.tex_file}...")
        print(f"  Mode: Quick Fix (no MATLAB execution)")
        
        # Read file
        try:
            content = self.read_file()
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
            
        # Extract listings
        listings = self.extract_matlab_listings(content)
        print(f"Found {len(listings)} MATLAB listing(s)")
        
        if not listings:
            print("No MATLAB listings found")
            return True
            
        # Process each listing
        fixed_listings = []
        total_fixes = 0
        
        for listing in listings:
            print(f"\n[Listing {listing['number']}]")
            
            # Apply common fixes
            fixed_code, fixes = self.fix_common_syntax_errors(listing['code'])
            
            if fixes:
                print(f"  [Fix] Applied {len(fixes)} fix(es):")
                for fix in fixes:
                    print(f"    - {fix}")
                total_fixes += len(fixes)
                
                if not dry_run:
                    fixed_listings.append({
                        'number': listing['number'],
                        'old_code': listing['code'],
                        'new_code': fixed_code,
                        'full_match': listing['full_match']
                    })
            else:
                print(f"  [OK] No common syntax errors found")
                
        # Replace code in file
        if fixed_listings and not dry_run:
            print(f"\n[Update] Replacing {len(fixed_listings)} listing(s) in file...")
            
            new_content = content
            for fixed in fixed_listings:
                # Reconstruct the full lstlisting environment
                new_listing = fixed['full_match'].replace(fixed['old_code'], fixed['new_code'])
                new_content = new_content.replace(fixed['full_match'], new_listing)
                
            # Write updated content
            try:
                self.write_file(new_content)
                print(f"  [Success] File updated: {self.tex_file}")
                print(f"  [Summary] Total fixes applied: {total_fixes}")
            except Exception as e:
                print(f"  [Error] Could not write file: {e}")
                return False
                
        elif dry_run:
            print(f"\n[Dry Run] Would apply {total_fixes} fix(es) to {len(fixed_listings)} listing(s)")
            
        print(f"\n[Complete] All listings processed!")
        return True
        

def main():
    parser = argparse.ArgumentParser(description='Quick fix MATLAB syntax errors in LaTeX files (no MATLAB execution)')
    parser.add_argument('tex_file', help='LaTeX file to process')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without modifying')
    
    args = parser.parse_args()
    
    fixer = MatlabListingQuickFixer(tex_file=args.tex_file)
    success = fixer.process_all(dry_run=args.dry_run)
    
    if success:
        print("\n[Success] All listings processed!")
        return 0
    else:
        print("\n[Error] Some listings could not be processed.")
        return 1
        

if __name__ == '__main__':
    import argparse
    sys.exit(main())
