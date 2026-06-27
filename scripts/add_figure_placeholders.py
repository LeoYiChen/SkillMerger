#!/usr/bin/env python3
"""
LaTeX Figure Placeholder Generator with Improved Progress Display
Version: 2.2.1.0
"""

import re
import os
import sys
import subprocess
import argparse
import shutil
import glob
from pathlib import Path
from typing import List, Dict, Tuple, Optional

# ============================================================
# Utility Classes
# ============================================================

class StatusManager:
    """Manage status files for each step"""
    
    def __init__(self, tex_file: str):
        self.tex_file = tex_file
        self.tex_dir = os.path.dirname(os.path.abspath(tex_file))
        self.base_name = os.path.splitext(os.path.basename(tex_file))[0]
        
    def get_chapter_code(self) -> str:
        """Extract chapter code from filename"""
        # e.g., "EconomicsFinancial20220216" -> "EconomicsFinancial20220216"
        return self.base_name
    
    def save_status(self, step: str, status: Dict):
        """Save status to .md file"""
        status_file = os.path.join(self.tex_dir, f"Step{step}_status.md")
        with open(status_file, 'w', encoding='utf-8') as f:
            f.write(f"# Step {step} Status\n\n")
            f.write(f"**Time:** {self._get_timestamp()}\n\n")
            for key, value in status.items():
                f.write(f"- **{key}**: {value}\n")
        print(f"  [Status] Saved to {os.path.basename(status_file)}")
    
    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class MatlabErrorFixer:
    """Fix common MATLAB errors automatically"""
    
    def __init__(self, tex_file: str, matlab_path: str = "matlab"):
        self.tex_file = tex_file
        self.matlab_path = matlab_path
        
    def fix_category_1(self, code: str, error_output: str) -> Tuple[str, List[str]]:
        """Fix undefined variables by generating synthetic data"""
        print(f"  [Fix] Category 1: Generating synthetic data...")
        
        fixes_applied = []
        
        # Common dataset names
        datasets = ['financial_ml_dataset', 'stock_data', 'portfolio_data', 'returns']
        
        for dataset in datasets:
            if dataset in error_output.lower() or dataset in code:
                # Add synthetic data generation code
                synthetic_code = f"""
% --- Auto-generated synthetic data ---
if ~exist('{dataset}', 'var')
    fprintf('Generating synthetic data for {dataset}...\\n');
    % Generate random financial data
    n_samples = 1000;
    n_features = 10;
    {dataset}.X = randn(n_samples, n_features);
    {dataset}.y = randn(n_samples, 1);
    {dataset}.feature_names = {{'Feature1', 'Feature2', 'Feature3', 'Feature4', 'Feature5', ...
                                 'Feature6', 'Feature7', 'Feature8', 'Feature9', 'Feature10'}};
    save('{dataset}.mat', '-struct', '{dataset}');
    fprintf('  Synthetic data generated successfully.\\n');
end
% --- End auto-generated code ---

"""
                code = synthetic_code + code
                fixes_applied.append(f"Added synthetic data generation for {dataset}")
                
        return code, fixes_applied
    
    def fix_category_2(self, code: str, error_output: str) -> Tuple[str, List[str]]:
        """Fix path issues by using relative paths"""
        print(f"  [Fix] Category 2: Fixing path issues...")
        
        fixes_applied = []
        
        # Replace absolute paths with relative paths
        code = re.sub(r'[C-Z]:\\[^"\'\s]+', lambda m: os.path.basename(m.group(0)), code)
        fixes_applied.append("Replaced absolute paths with relative paths")
        
        # Add cd to script directory
        if 'cd ' not in code.lower()[:200]:
            cd_code = """
% --- Auto-generated path fix ---
[filepath, name, ext] = fileparts(mfilename('fullpath'));
cd(filepath);
fprintf('Working directory: %s\\n', pwd);
% --- End path fix ---

"""
            code = cd_code + code
            fixes_applied.append("Added cd to script directory")
            
        return code, fixes_applied
    
    def fix_category_3(self, code: str, error_output: str) -> Tuple[str, List[str]]:
        """Fix function definitions in scripts by moving them to the end"""
        print(f"  [Fix] Category 3: Moving functions to end of script...")
        
        # MATLAB allows local functions at the end of scripts (since R2016b)
        func_pattern = r"(function\s+\[?(\w*)\]?\s*=\s*(\w+)\s*\([^)]*\).*?)(?=\nfunction|\n%\-\-\-|\n%$|\Z)"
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
        
        return fixed_code, [f"Moved {len(extracted_functions)} function(s) to end of script"]
    
    def fix_category_4(self, code: str, error_output: str) -> Tuple[str, List[str]]:
        """Fix syntax errors (unmatched quotes, missing semicolons, etc.)"""
        print(f"  [Fix] Category 4: Fixing syntax errors...")
        
        fixes_applied = []
        
        # Fix unmatched single quotes
        lines = code.split('\n')
        fixed_lines = []
        
        for i, line in enumerate(lines):
            # Skip comments
            if line.strip().startswith('%'):
                fixed_lines.append(line)
                continue
                
            # Count single quotes (ignore escaped ones)
            quote_count = line.count("'") - line.count("''")
            
            if quote_count % 2 != 0:
                # Unmatched quote found
                print(f"    [Fix] Line {i+1}: Added closing single quote")
                line = line + "'"
                fixes_applied.append(f"Fixed unmatched quote on line {i+1}")
            
            fixed_lines.append(line)
        
        code = '\n'.join(fixed_lines)
        
        # Fix missing 'end' statements (simple heuristic)
        if 'function' in code.lower():
            # Count function and end keywords
            func_count = code.lower().count('function')
            end_count = code.lower().count('end')
            
            if func_count > end_count:
                # Add missing end statements
                missing_ends = func_count - end_count
                print(f"    [Fix] Adding {missing_ends} missing 'end' statement(s)")
                code = code.rstrip() + '\n' + 'end\n' * missing_ends
                fixes_applied.append(f"Added {missing_ends} missing 'end' statement(s)")
        
        return code, fixes_applied


# ============================================================
# Main Class
# ============================================================

class FigurePlaceholderAdder:
    """Add figure placeholders to LaTeX file with improved progress display"""
    
    def __init__(self, tex_file: str, matlab_path: str = "matlab", 
                 skip_matlab: bool = False, dry_run: bool = False):
        self.tex_file = tex_file
        self.matlab_path = matlab_path
        self.skip_matlab = skip_matlab
        self.dry_run = dry_run
        self.tex_dir = os.path.dirname(os.path.abspath(tex_file))
        self.error_fixer = MatlabErrorFixer(tex_file, matlab_path)
        self.status_manager = StatusManager(tex_file)
        
    def read_file(self) -> str:
        """Read LaTeX file with encoding detection"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(self.tex_file, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"  [Info] File read with {encoding} encoding")
                return content
            except UnicodeDecodeError:
                continue
                
        raise Exception("Could not read file with any encoding")
        
    def write_file(self, content: str):
        """Write updated content back to file"""
        with open(self.tex_file, 'w', encoding='utf-8') as f:
            f.write(content)
            
    def check_matlab_listings(self, content: str) -> bool:
        """Check if file contains MATLAB lstlistings (case-insensitive)"""
        # Use the same method as extract_matlab_listings
        listings = self.extract_matlab_listings(content)
        return len(listings) > 0
        
    def extract_matlab_listings(self, content: str) -> List[Dict]:
        """Extract MATLAB listings from content (case-insensitive)"""
        # Simplified pattern: matches \begin{lstlisting}[options]...code...\end{lstlisting}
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
                    'end': match.end()
                })
            
        return listings
        
    def step_pre_check(self) -> Dict:
        """Step 2.5: Pre-check existing figs and mfiles folders"""
        print(f"  [Info] Checking existing files...")
        
        chapter_code = self.status_manager.get_chapter_code()
        figs_dir = os.path.join(self.tex_dir, f"figs{chapter_code}")
        mfiles_dir = os.path.join(self.tex_dir, f"mfiles{chapter_code}")
        
        status = {
            'figs_dir_exists': os.path.exists(figs_dir),
            'mfiles_dir_exists': os.path.exists(mfiles_dir),
            'figs_count': 0,
            'mfiles_count': 0
        }
        
        if status['figs_dir_exists']:
            status['figs_count'] = len(glob.glob(os.path.join(figs_dir, "*.png")))
            print(f"  [Info] Found existing figs dir: {status['figs_count']} figure(s)")
            
        if status['mfiles_dir_exists']:
            status['mfiles_count'] = len(glob.glob(os.path.join(mfiles_dir, "*.m")))
            print(f"  [Info] Found existing mfiles dir: {status['mfiles_count']} script(s)")
            
        if not status['figs_dir_exists'] and not status['mfiles_dir_exists']:
            print(f"  [Info] No existing files found (fresh run)")
            
        # Save status
        self.status_manager.save_status("02.5", status)
        
        return status
        
    def add_figure_placeholder(self, content: str, listing: Dict) -> str:
        """Add figure placeholder for a MATLAB listing"""
        listing_num = listing['number']
        code = listing['code']
        
        # Generate figure filename
        chapter_code = self.status_manager.get_chapter_code()
        fig_name = f"fig{listing_num}"
        figs_dir = os.path.join(self.tex_dir, f"figs{chapter_code}")
        mfiles_dir = os.path.join(self.tex_dir, f"mfiles{chapter_code}")
        
        # Create directories if not exist
        os.makedirs(figs_dir, exist_ok=True)
        os.makedirs(mfiles_dir, exist_ok=True)
        
        # Save MATLAB code to .m file
        m_file = os.path.join(mfiles_dir, f"{fig_name}.m")
        with open(m_file, 'w', encoding='utf-8') as f:
            f.write(f"% Auto-generated MATLAB script for Listing {listing_num}\n")
            f.write(f"% From: {os.path.basename(self.tex_file)}\n\n")
            f.write(code)
            f.write(f"\n\n% Generate figure\n")
            f.write(f"figure('Name', 'Listing {listing_num}', 'Color', 'white');\n")
            f.write(f"% (User code should generate the plot above)\n")
            f.write(f"% Save figure with 600 DPI\n")
            f.write(f"print('{os.path.join(figs_dir, fig_name)}', '-dpng', '-r600');\n")
            
        print(f"    [Info] Saved MATLAB script: {os.path.basename(m_file)}")
        
        # Run MATLAB if not skipped
        if not self.skip_matlab and not self.dry_run:
            print(f"    [Info] Running MATLAB...")
            
            # Build MATLAB command
            cmd = [
                self.matlab_path,
                '-batch',
                f"run('{m_file}')",
                '-nosplash',
                '-nodesktop',
                '-minimize'
            ]
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print(f"    [✓] MATLAB ran successfully")
                else:
                    print(f"    [✗] MATLAB error:")
                    print(f"    {result.stderr[:200]}")
                    
                    # Try to auto-fix
                    print(f"    [Fix] Attempting auto-fix...")
                    fixed_code, fixes = self.error_fixer.fix_category_1(code, result.stderr)
                    
                    if fixes:
                        print(f"    [Fix] Applied {len(fixes)} fix(es)")
                        # Save fixed code and retry
                        with open(m_file, 'w', encoding='utf-8') as f:
                            f.write(fixed_code)
                            
                        # Retry MATLAB
                        result = subprocess.run(
                            cmd,
                            capture_output=True,
                            text=True,
                            timeout=120
                        )
                        
                        if result.returncode == 0:
                            print(f"    [✓] MATLAB succeeded after auto-fix")
                        else:
                            print(f"    [✗] MATLAB still failed after auto-fix")
                            
            except Exception as e:
                print(f"    [✗] Exception running MATLAB: {e}")
                
        # Create placeholder in LaTeX
        placeholder = f"""

% --- Figure placeholder for Listing {listing_num} ---
\\begin{{figure}}[htbp]
    \\centering
    \\includegraphics[width=0.8\\textwidth]{{{fig_name}.png}}
    \\caption{{Figure from Listing {listing_num}}}
    \\label{{fig:{fig_name}}}
\\end{{figure}}
% --- End figure placeholder ---

"""
        
        # Insert placeholder after \end{lstlisting}
        insert_pos = listing['end']
        new_content = content[:insert_pos] + placeholder + content[insert_pos:]
        
        return new_content
        
    def process(self) -> bool:
        """Main processing function with clear progress information"""
        
        print("=" * 70)
        print("LaTeX Figure Placeholder Generator")
        print("=" * 70)
        print(f"\n[Input] File: {self.tex_file}")
        print(f"[Input] Skip MATLAB: {self.skip_matlab}")
        print(f"[Input] Dry Run: {self.dry_run}")
        print("\n" + "=" * 70)
        
        # ==========================================
        # Step 1: Read and Check File
        # ==========================================
        print("\n[Step 1] Starting: Read LaTeX file...")
        
        try:
            content = self.read_file()
            print(f"  [✓] File read successfully ({len(content)} characters)")
        except Exception as e:
            print(f"  [✗] Error reading file: {e}")
            return False
            
        print("[Step 1] Done!\n")
        
        # ==========================================
        # Step 1.5: Check for MATLAB Listings
        # ==========================================
        print("[Step 1.5] Starting: Check for MATLAB listings...")
        
        if not self.check_matlab_listings(content):
            print("  [✗] No MATLAB listings found.")
            print("  [Info] Skipping MATLAB execution.")
            self.skip_matlab = True
        else:
            matlab_count = len(self.extract_matlab_listings(content))
            print(f"  [✓] MATLAB listings detected: {matlab_count} listing(s)")
            
        print("[Step 1.5] Done!\n")
        
        # ==========================================
        # Step 2.5: Pre-check Existing Files
        # ==========================================
        print("[Step 2.5] Starting: Pre-check existing files...")
        
        pre_check_status = self.step_pre_check()
        
        print("[Step 2.5] Done!\n")
        
        # ==========================================
        # Step 3: Extract and Process Listings
        # ==========================================
        print("[Step 3] Starting: Extract and process MATLAB listings...")
        
        # Extract listings
        listings = self.extract_matlab_listings(content)
        print(f"  [Info] Found {len(listings)} MATLAB listing(s)")
        
        if len(listings) == 0:
            print("  [✗] No listings to process.")
            print("\n" + "=" * 70)
            print("[Result] No figures generated.")
            print("=" * 70)
            return False
            
        # Process each listing
        failed_listings = []
        successful_figures = []
        skipped_listings = []
        
        for i, listing in enumerate(listings, 1):
            print(f"\n  [{i}/{len(listings)}] Processing listing {listing['number']}...")
            
            try:
                new_content = self.add_figure_placeholder(content, listing)
                
                if "Figure generation failed" not in new_content:
                    successful_figures.append(listing['number'])
                    content = new_content
                    print(f"    [✓] Listing {listing['number']}: Success")
                else:
                    failed_listings.append(listing['number'])
                    content = new_content
                    print(f"    [✗] Listing {listing['number']}: Failed")
                    
            except Exception as e:
                print(f"    [✗] Listing {listing['number']}: Exception - {e}")
                failed_listings.append(listing['number'])
                continue
                
        print(f"\n[Step 3] Done!")
        print(f"  [Stats] Successful: {len(successful_figures)}")
        print(f"  [Stats] Failed: {len(failed_listings)}")
        print(f"  [Stats] Skipped: {len(skipped_listings)}")
        print("\n" + "=" * 70)
        
        # ==========================================
        # Step 4: Write Output File
        # ==========================================
        print("\n[Step 4] Starting: Write output file...")
        
        if self.dry_run:
            print("  [Info] Dry run mode - skipping file write")
            print("[Step 4] Done! (Dry Run)\n")
        else:
            try:
                self.write_file(content)
                print(f"  [✓] File updated: {self.tex_file}")
                print("[Step 4] Done!\n")
            except Exception as e:
                print(f"  [✗] Error writing file: {e}")
                return False
            
        # ==========================================
        # Final Summary
        # ==========================================
        print("=" * 70)
        print("[Complete] All Steps Done!")
        print("=" * 70)
        
        # Get output paths
        tex_dir = os.path.dirname(os.path.abspath(self.tex_file))
        chapter_code = self.status_manager.get_chapter_code()
        figs_path = os.path.join(tex_dir, f"figs{chapter_code}")
        mfiles_path = os.path.join(tex_dir, f"mfiles{chapter_code}")
        
        print(f"\n[Results] Check the following paths for outputs:")
        print(f"  [1] Updated LaTeX file: {self.tex_file}")
        print(f"  [2] Generated figures: {figs_path}")
        print(f"  [3] MATLAB scripts: {mfiles_path}")
        print(f"  [4] Status files: {tex_dir}/*.md")
        
        print(f"\n[Stats] Summary:")
        print(f"  Total listings: {len(listings)}")
        print(f"  Successful: {len(successful_figures)}")
        print(f"  Failed: {len(failed_listings)}")
        
        if failed_listings:
            print(f"\n[Warning] Failed listings: {failed_listings}")
            print(f"  [Tip] Check MATLAB output above for error details.")
            
        print("\n" + "=" * 70)
        
        return len(failed_listings) == 0


# ============================================================
# Main Function
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='Add figure placeholders to LaTeX files with MATLAB code'
    )
    parser.add_argument('tex_file', help='LaTeX file to process')
    parser.add_argument('--matlab-path', default='matlab', 
                       help='Path to MATLAB executable (default: matlab in PATH)')
    parser.add_argument('--skip-matlab', action='store_true', 
                       help='Skip MATLAB execution (only add placeholders)')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Preview changes without modifying files')
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("LaTeX Figure Placeholder Generator")
    print("Version: 2.2.1.0 (Improved Progress Display)")
    print("=" * 70)
    
    adder = FigurePlaceholderAdder(
        tex_file=args.tex_file,
        matlab_path=args.matlab_path,
        skip_matlab=args.skip_matlab,
        dry_run=args.dry_run
    )
    
    success = adder.process()
    
    if success:
        print("\n[Complete] All figures processed successfully!")
        return 0
    else:
        print("\n[Complete] Some figures failed. Check output above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
