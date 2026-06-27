#!/usr/bin/env python3
"""
Fix MATLAB listings in LaTeX files
Version: 2.2.0.7
- Category 3 fix: Integrates functions into script (move to end)
- No separate .m files needed
"""

import re
import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import List, Dict, Tuple

class MatlabListingFixer:
    def __init__(self, tex_file: str, matlab_path: str = "matlab"):
        self.tex_file = tex_file
        self.matlab_path = matlab_path
        self.tex_dir = os.path.dirname(os.path.abspath(tex_file))
        
    def read_file(self) -> str:
        """Read TeX file with encoding detection"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(self.tex_file, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
                
        raise ValueError(f"Could not read {self.tex_file} with any encoding")
        
    def write_file(self, content: str):
        """Write content back to TeX file"""
        with open(self.tex_file, 'w', encoding='utf-8') as f:
            f.write(content)
            
    def extract_listings(self, content: str) -> List[Dict]:
        """Extract MATLAB listings from content (case-insensitive)"""
        # Fixed pattern: matches \begin{lstlisting}[options] ... \end{lstlisting}
        # Looks for language=matlab (case-insensitive)
        pattern = r'\\begin\{lstlisting\}\[([^\]]*?)\](.*?)\\end\{lstlisting\}'
        matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
        
        listings = []
        for i, match in enumerate(matches, 1):
            options = match.group(1)  # Options like "language=matlab, caption=..."
            code = match.group(2).strip()
            
            # Check if this is a MATLAB listing (case-insensitive)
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
        
    def classify_error(self, error_output: str) -> int:
        """Classify MATLAB error into 4 categories"""
        error_lower = error_output.lower()
        
        # Category 1: Missing data files
        if any(keyword in error_lower for keyword in 
               ['file not found', 'cannot open', 'no such file', 'does not exist']):
            return 1
            
        # Category 2: Undefined variables/functions
        if any(keyword in error_lower for keyword in
               ['undefined variable', 'undefined function', 'unrecognized', 'not defined']):
            return 2
            
        # Category 3: Function definitions in scripts
        if any(keyword in error_lower for keyword in
               ['function definition', 'cannot be defined', 'function keyword', 'script cannot']):
            return 3
            
        # Category 4: Other errors
        return 4
        
    def fix_category_1(self, code: str, error_output: str) -> str:
        """Fix missing data file errors by generating synthetic data"""
        print(f"  [Fix] Category 1: Generating synthetic data...")
        
        # Extract filename from error
        filename_match = re.search(r"['\"]([^'\"]+\.\w+)['\"]", error_output)
        if not filename_match:
            return code
            
        missing_file = filename_match.group(1)
        
        # Add synthetic data generation code at beginning
        synthetic_code = f"""
% Generated synthetic data for {missing_file}
if ~exist('{missing_file}', 'file')
    fprintf('Generating synthetic data: {missing_file}\\n');
    rng(42);  % For reproducibility
    n_samples = 100;
    n_features = 10;
    X = randn(n_samples, n_features);
    y = randn(n_samples, 1);
    save('{missing_file}', 'X', 'y');
end
load('{missing_file}');
"""
        
        # Insert at beginning of code
        fixed_code = synthetic_code + "\n" + code
        return fixed_code
        
    def fix_category_2(self, code: str, error_output: str) -> str:
        """Fix undefined variable errors by adding variable definitions"""
        print(f"  [Fix] Category 2: Adding missing variable definitions...")
        
        # Extract variable name from error
        var_match = re.search(r"undefined variable:?\s*(\w+)", error_output, re.IGNORECASE)
        if not var_match:
            var_match = re.search(r"unrecognized function or variable '(\w+)'", error_output, re.IGNORECASE)
        
        if var_match:
            var_name = var_match.group(1)
            
            # Add variable definition at beginning
            definition = f"""
% Added missing variable definition
if ~exist('{var_name}', 'var')
    fprintf('Defining missing variable: {var_name}\\n');
    {var_name} = [];  % TODO: Initialize with appropriate value
end
"""
            fixed_code = definition + "\n" + code
            return fixed_code
            
        return code
        
    def fix_category_3(self, code: str, error_output: str) -> Tuple[str, List[str]]:
        """Fix function definitions in scripts by moving them to the end"""
        print(f"  [Fix] Category 3: Moving functions to end of script...")
        
        # Find all function definitions
        # MATLAB allows local functions at the end of scripts (since R2016b)
        func_pattern = r"(function\s+\[?(\w*)\]?\s*=\s*(\w+)\s*\([^)]*\).*?)(?=\nfunction|\n%---|\n%$|\Z)"
        functions = re.findall(func_pattern, code, re.DOTALL)
        
        if not functions:
            # Try simpler pattern
            func_pattern = r"(function\s+.*?)(?=\nfunction|\n%$|\Z)"
            functions = re.findall(func_pattern, code, re.DOTALL)
        
        if not functions:
            print(f"  [Fix] No functions found to move")
            return code, []
        
        # Extract function codes
        extracted_functions = []
        for func in functions:
            if isinstance(func, tuple):
                func_code = func[0]
            else:
                func_code = func
            extracted_functions.append(func_code)
        
        # Remove functions from main code
        main_code = code
        for func_code in extracted_functions:
            main_code = main_code.replace(func_code, "")
        
        # Clean up main code (remove extra blank lines)
        main_code = re.sub(r'\n{3,}', '\n\n', main_code)
        main_code = main_code.strip()
        
        # Append functions to the end of the script
        fixed_code = main_code + "\n\n" + "%" * 80 + "\n% Local Functions\n" + "%" * 80 + "\n\n"
        
        for func_code in extracted_functions:
            # Clean up function code
            func_code = func_code.strip()
            fixed_code += func_code + "\n\n"
        
        print(f"  [Fix] Moved {len(extracted_functions)} function(s) to end of script")
        print(f"  [Fix] Script is now self-contained (no external dependencies)")
        
        return fixed_code, []
    def fix_category_4(self, code: str, error_output: str) -> str:
        """Fix other common MATLAB errors"""
        print(f"  [Fix] Category 4: Applying common fixes...")
        
        fixed_code = code
        
        # Fix 1: Replace + with strcat for string concatenation
        # (MATLAB uses + for numeric addition, not string concatenation)
        if "'" in code or '"' in code:
            # Simple heuristic: if + is used between strings, replace with strcat
            fixed_code = re.sub(r"(\'[^\']+\')\s*\+\s*(\'[^\']+\')", r"strcat(\1, \2)", fixed_code)
            fixed_code = re.sub(r'("[^"]+")\s*\+\s*("[^"]+")', r"strcat(\1, \2)", fixed_code)
        
        # Fix 2: Add clear all at beginning
        if not fixed_code.strip().startswith('clear'):
            fixed_code = "clear all;\nclose all;\nclc;\n\n" + fixed_code
            
        # Fix 3: Ensure file ends with newline
        if not fixed_code.endswith('\n'):
            fixed_code += '\n'
            
        return fixed_code
        
    def fix_code(self, code: str, error_output: str) -> Tuple[str, bool, int]:
        """Attempt to fix MATLAB code based on error classification"""
        category = self.classify_error(error_output)
        
        print(f"  [Fix] Error classified as Category {category}")
        
        if category == 1:
            fixed_code = self.fix_category_1(code, error_output)
            return fixed_code, True, category
        elif category == 2:
            fixed_code = self.fix_category_2(code, error_output)
            return fixed_code, True, category
        elif category == 3:
            fixed_code, extracted = self.fix_category_3(code, error_output)
            return fixed_code, len(extracted) > 0, category
        elif category == 4:
            fixed_code = self.fix_category_4(code, error_output)
            return fixed_code, True, category
            
        return code, False, category
        
    def test_matlab_code(self, code: str, listing_num: int) -> Tuple[bool, str]:
        """Test if MATLAB code runs successfully"""
        # Write test script
        test_file = os.path.join(self.tex_dir, f"test_listing_{listing_num}.m")
        
        matlab_code = f"""{code}

% Test if code runs without errors
fprintf('Listing {listing_num} test passed\\n');
"""
        
        with open(test_file, 'w') as f:
            f.write(matlab_code)
            
        # Run MATLAB
        try:
            result = subprocess.run(
                [self.matlab_path, "-batch", f"test_listing_{listing_num}"],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=self.tex_dir
            )
            
            # Clean up test file
            if os.path.exists(test_file):
                os.remove(test_file)
                
            if result.returncode == 0:
                return True, result.stdout
            else:
                return False, result.stderr
                
        except Exception as e:
            return False, str(e)
            
    def process_listing(self, listing: Dict, dry_run: bool = False) -> Tuple[bool, str]:
        """Process a single listing: test, fix if needed, replace if successful"""
        print(f"\n[Listing {listing['number']}]")
        print(f"  [Test] Running MATLAB code...")
        
        # Test original code
        success, output = self.test_matlab_code(listing['code'], listing['number'])
        
        if success:
            print(f"  [Success] Code runs without errors")
            return True, listing['code']
            
        # Code failed, try to fix
        print(f"  [Error] {output[:200]}...")
        
        if dry_run:
            print(f"  [Dry Run] Would attempt to fix the code")
            return False, listing['code']
            
        # Attempt to fix
        fixed_code, fix_success, category = self.fix_code(listing['code'], output)
        
        if not fix_success:
            print(f"  [Fail] Could not fix automatically")
            return False, listing['code']
            
        # Test fixed code
        print(f"  [Test] Testing fixed code...")
        test_success, test_output = self.test_matlab_code(fixed_code, listing['number'])
        
        if test_success:
            print(f"  [Success] Fixed code runs successfully")
            return True, fixed_code
        else:
            print(f"  [Fail] Fixed code still has errors: {test_output[:200]}...")
            return False, listing['code']
            
    def process_all(self, dry_run: bool = False, force: bool = False) -> bool:
        """Process all MATLAB listings in the file"""
        print(f"Processing {self.tex_file}...")
        print(f"  Dry run: {dry_run}, Force: {force}")
        
        # Read file
        try:
            content = self.read_file()
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
            
        # Extract listings
        listings = self.extract_listings(content)
        print(f"Found {len(listings)} MATLAB listing(s)")
        
        if not listings:
            print("No MATLAB listings found")
            return True
            
        # Process each listing
        fixed_listings = []
        
        for listing in listings:
            success, new_code = self.process_listing(listing, dry_run)
            
            if success and not dry_run:
                fixed_listings.append({
                    'number': listing['number'],
                    'old_code': listing['code'],
                    'new_code': new_code,
                    'full_match': listing['full_match']
                })
                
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
            except Exception as e:
                print(f"  [Error] Could not write file: {e}")
                return False
                
        # Summary
        print(f"\n[Summary]")
        print(f"  Total listings: {len(listings)}")
        print(f"  Fixed: {len(fixed_listings)}")
        print(f"  Failed: {len(listings) - len(fixed_listings)}")
        
        return len(fixed_listings) == len(listings)


def main():
    parser = argparse.ArgumentParser(description='Fix MATLAB listings in LaTeX files')
    parser.add_argument('tex_file', help='LaTeX file to process')
    parser.add_argument('--matlab-path', default='matlab', help='Path to MATLAB executable')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without modifying')
    parser.add_argument('--force', action='store_true', help='Apply fixes without confirmation')
    
    args = parser.parse_args()
    
    fixer = MatlabListingFixer(
        tex_file=args.tex_file,
        matlab_path=args.matlab_path
    )
    
    success = fixer.process_all(dry_run=args.dry_run, force=args.force)
    
    if success:
        print("\n[Complete] All listings processed successfully!")
        return 0
    else:
        print("\n[Complete] Some listings could not be fixed.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
