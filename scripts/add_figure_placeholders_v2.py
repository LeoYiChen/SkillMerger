#!/usr/bin/env python3
"""
LaTeX Figure Placeholder Generator - Updated for User Requirements
Version: 2.3.0.0
"""

import re
import os
import sys
import subprocess
import argparse
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

# ============================================================
# Configuration
# ============================================================

class Config:
    """Configuration for file naming and paths"""
    
    # Figure formats to generate
    FIGURE_FORMATS = ['.png', '.jpg', '.eps', '.fig']
    
    # LaTeX figure placeholder template
    FIGURE_TEMPLATE = r"""
\begin{{figure}}[htbp]
\centering
\includegraphics[scale=0.7]{{{fig_path}}}
\caption{{{caption}}}
\label{{{label}}}
\end{{figure}}
"""


# ============================================================
# Utility Classes
# ============================================================

class PathManager:
    """Manage file paths and naming conventions"""
    
    def __init__(self, tex_file: str):
        self.tex_file = os.path.abspath(tex_file)
        self.tex_dir = os.path.dirname(self.tex_file)
        self.tex_filename = os.path.basename(tex_file)
        
        # Extract chapter info from parent directory name
        # e.g., ".../C0307Economics/EconomicsFinancial20220216.tex"
        self.parent_dir = os.path.basename(self.tex_dir)
        
        # Extract chapter code (e.g., "C0307" from "C0307Economics")
        match = re.match(r'(C\d{4})', self.parent_dir)
        if match:
            self.chapter_code = match.group(1)  # "C0307"
            self.chapter_name = self.parent_dir[len(self.chapter_code):]  # "Economics"
        else:
            # Fallback: use parent_dir as chapter code
            self.chapter_code = self.parent_dir
            self.chapter_name = ""
            
        # Folder names
        self.figs_folder = f"figs{self.parent_dir}"  # "figsC0307Economics"
        self.mfiles_folder = f"mfiles{self.parent_dir}"  # "mfilesC0307Economics"
        
        # Full paths
        self.figs_path = os.path.join(self.tex_dir, self.figs_folder)
        self.mfiles_path = os.path.join(self.tex_dir, self.mfiles_folder)
        
        # Relative path for LaTeX \includegraphics
        # e.g., "P03/P0302main/C0307Economics/figsC0307Economics"
        self.relative_path = self._get_relative_path()
        
    def _get_relative_path(self) -> str:
        """Get relative path from tex file to figs folder for LaTeX"""
        # Try to find a common root (e.g., "03-tex" or "P03")
        tex_dir_parts = self.tex_dir.split(os.sep)
        
        # Look for common root markers - prefer shorter paths
        root_markers = ['03-tex', 'P03']
        root_index = -1
        
        for i, part in enumerate(tex_dir_parts):
            if part in root_markers:
                root_index = i
                break
                
        if root_index >= 0:
            # Build relative path from root marker
            rel_parts = tex_dir_parts[root_index:]
            rel_path = '/'.join(rel_parts)  # Use forward slash for LaTeX
            return f"{rel_path}/{self.figs_folder}"
        else:
            # Fallback: use only figs folder name
            return self.figs_folder
            
    def get_figure_path(self, fig_name: str, format: str = '') -> str:
        """Get full path for a figure file"""
        if format:
            filename = f"{fig_name}{format}"
        else:
            filename = fig_name
        return os.path.join(self.figs_path, filename)
        
    def get_mfile_path(self, fig_name: str) -> str:
        """Get full path for an m-file"""
        filename = f"{fig_name}.m"
        return os.path.join(self.mfiles_path, filename)
        
    def get_latex_figure_path(self, fig_name: str) -> str:
        """Get LaTeX path for \\includegraphics"""
        return f"{self.relative_path}/{fig_name}"


class StatusManager:
    """Manage status files for each step"""
    
    def __init__(self, tex_file: str):
        self.tex_file = tex_file
        self.tex_dir = os.path.dirname(os.path.abspath(tex_file))
        
    def save_status(self, step: str, status: Dict):
        """Save status to .md file"""
        status_file = os.path.join(self.tex_dir, f"Step{step}_status.md")
        with open(status_file, 'w', encoding='utf-8') as f:
            f.write(f"# Step {step} Status\n\n")
            f.write(f"**File:** `{os.path.basename(self.tex_file)}`\n")
            f.write(f"**Time:** `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n\n")
            f.write("---\n\n")
            
            for key, value in status.items():
                if isinstance(value, list):
                    f.write(f"## {key}\n\n")
                    for item in value:
                        f.write(f"- {item}\n")
                    f.write("\n")
                else:
                    f.write(f"## {key}\n\n")
                    f.write(f"- **Value:** {value}\n\n")
                    
        print(f"  [Status] Saved to {os.path.basename(status_file)}")


# ============================================================
# Main Class
# ============================================================

class FigurePlaceholderAdder:
    """Add figure placeholders to LaTeX file"""
    
    def __init__(self, tex_file: str, matlab_path: str = "matlab", 
                 skip_matlab: bool = False, dry_run: bool = False):
        self.tex_file = tex_file
        self.matlab_path = matlab_path
        self.skip_matlab = skip_matlab
        self.dry_run = dry_run
        
        # Initialize path manager
        self.paths = PathManager(tex_file)
        self.status = StatusManager(tex_file)
        
        print(f"  [Info] Chapter code: {self.paths.chapter_code}")
        print(f"  [Info] Chapter name: {self.paths.chapter_name}")
        print(f"  [Info] Figs folder: {self.paths.figs_folder}")
        print(f"  [Info] MFiles folder: {self.paths.mfiles_folder}")
        print(f"  [Info] Relative path: {self.paths.relative_path}")
        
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
            
    def extract_matlab_listings(self, content: str, chapter_label: str = None) -> List[Dict]:
        """Extract MATLAB listings from content (case-insensitive)"""
        # If chapter_label is provided, use it to standardize listing labels
        # Pattern to match lstlisting environments with language=matlab
        pattern = r'\\begin\{lstlisting\}\[([^\]]*?)\](.*?)\\end\{lstlisting\}'
        matches = re.finditer(pattern, content, re.DOTALL | re.IGNORECASE)
        
        listings = []
        for i, match in enumerate(matches, 1):
            options = match.group(1)  # Options like "language=matlab, caption=..."
            code = match.group(2).strip()
            
            # Check if this is a MATLAB listing (case-insensitive)
            if 'language' in options.lower() and 'matlab' in options.lower():
                # Try to extract caption from options
                caption_match = re.search(r'caption\s*=\s*{([^}]*)}', options, re.IGNORECASE)
                caption = caption_match.group(1) if caption_match else f"Figure from Listing {i}"
                
                # Try to extract label from options
                label_match = re.search(r'label\s*=\s*{([^}]*)}', options, re.IGNORECASE)
                label = label_match.group(1) if label_match else f"listing_{i:02d}"
                
                # Standardize label if chapter_label is provided
                if chapter_label and label.startswith('chapter_'):
                    # Find the second underscore to extract the suffix
                    first_underscore = label.find('_')
                    if first_underscore != -1:
                        second_underscore = label.find('_', first_underscore + 1)
                        if second_underscore != -1:
                            suffix = label[second_underscore:]  # e.g., '_example_neuroComprehensive'
                            standardized_label = chapter_label + suffix
                            print(f"    [Info] Standardized label: {label} -> {standardized_label}")
                            label = standardized_label
                
                listings.append({
                    'number': i,
                    'code': code,
                    'options': options,
                    'caption': caption,
                    'label': label,
                    'start': match.start(),
                    'end': match.end(),
                    'match_obj': match
                })
            
        return listings
        
    def create_folders(self):
        """Create figs and mfiles folders if they don't exist"""
        print(f"\n  [Step 2.5] Checking folders...")
        
        # Check and create figs folder
        if not os.path.exists(self.paths.figs_path):
            print(f"    [Info] Creating figs folder: {self.paths.figs_folder}")
            os.makedirs(self.paths.figs_path, exist_ok=True)
        else:
            print(f"    [Info] Figs folder already exists")
            
        # Check and create mfiles folder
        if not os.path.exists(self.paths.mfiles_path):
            print(f"    [Info] Creating mfiles folder: {self.paths.mfiles_folder}")
            os.makedirs(self.paths.mfiles_path, exist_ok=True)
        else:
            print(f"    [Info] MFiles folder already exists")
            
        # Save status
        status = {
            'Chapter Code': self.paths.chapter_code,
            'Figs Folder': {
                'Path': self.paths.figs_path,
                'Exists': os.path.exists(self.paths.figs_path)
            },
            'MFiles Folder': {
                'Path': self.paths.mfiles_path,
                'Exists': os.path.exists(self.paths.mfiles_path)
            }
        }
        self.status.save_status("02.5", status)
        
    def generate_figure_name(self, listing: Dict, index: int) -> str:
        """Generate figure name based on chapter code, index, and label"""
        # Get label from listing
        label = listing.get('label', f"listing_{index:02d}")
        
        # Sanitize label for filename (replace spaces and special chars with underscores)
        label_clean = re.sub(r'[^a-zA-Z0-9_]', '_', label)
        # Remove consecutive underscores
        label_clean = re.sub(r'_+', '_', label_clean)
        # Remove leading/trailing underscores
        label_clean = label_clean.strip('_')
        
        # Format: figC0307_01_chapter_EFA_example_portfolio
        return f"fig{self.paths.chapter_code}_{index:02d}_{label_clean}"
        
    def run_matlab_and_generate_figures(self, listing: Dict, fig_name: str) -> bool:
        """Run MATLAB code and generate figures in multiple formats"""
        if self.skip_matlab or self.dry_run:
            print(f"    [Info] Skipping MATLAB execution (skip_matlab={self.skip_matlab}, dry_run={self.dry_run})")
            return True
            
        print(f"    [Step 3.{fig_name}] Starting: Generate figures for {fig_name}...")
        
        # Create MATLAB script
        m_file = self.paths.get_mfile_path(fig_name)
        
        # Define figure file paths
        fig_files = {
            'png': self.paths.get_figure_path(fig_name, '.png'),
            'jpg': self.paths.get_figure_path(fig_name, '.jpg'),
            'eps': self.paths.get_figure_path(fig_name, '.eps'),
            'fig': self.paths.get_figure_path(fig_name, '.fig')
        }
        
        # Check if all figure files already exist
        all_exist = all(os.path.exists(f) for f in fig_files.values())
        if all_exist:
            print(f"    [Info] [Step 3.{fig_name}] All figure files already exist, skipping MATLAB execution")
            print(f"    [Info] Generated figure files:")
            for fmt, path in fig_files.items():
                rel_path = os.path.relpath(path, self.paths.tex_dir)
                print(f"           ✓ {rel_path}")
            return True
        
        matlab_code = f"""% Auto-generated MATLAB script for {fig_name}
% From: {os.path.basename(self.tex_file)}
% Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

% Clear memory before running
clear all;
close all;
home;

% Change to tex directory
cd '{self.paths.tex_dir}';

% User's MATLAB code
{listing['code']}

% Generate figures in multiple formats
fig_path_base = '{self.paths.get_figure_path(fig_name)}';

% PNG
print(fig_path_base, '-dpng', '-r600');
fprintf('Figure saved: {fig_name}.png (600 DPI)\\n');

% JPG
print(fig_path_base, '-djpeg', '-r600');
fprintf('Figure saved: {fig_name}.jpg (600 DPI)\\n');

% EPS
print(fig_path_base, '-depsc', '-r600');
fprintf('Figure saved: {fig_name}.eps (600 DPI)\\n');

% FIG (MATLAB figure file)
savefig('{self.paths.get_figure_path(fig_name, ".fig")}');
fprintf('Figure saved: {fig_name}.fig\\n');

% Close all figures
close all;
fprintf('All figures closed.\\n');
"""
        
        # Show figure generation status
        print(f"    [Info] Figure files to be generated:")
        for fmt, path in fig_files.items():
            rel_path = os.path.relpath(path, self.paths.tex_dir)
            print(f"           - {rel_path}")
        
        # Write MATLAB script
        with open(m_file, 'w', encoding='utf-8') as f:
            f.write(matlab_code)
        print(f"    [Info] Saved MATLAB script: {os.path.basename(m_file)}")
        
        # Run MATLAB
        cmd = [
            self.matlab_path,
            '-batch',
            f"run('{m_file}')",
            '-nosplash',
            '-nodesktop'
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                print(f"    [✓] [Step 3.{fig_name}] Done: MATLAB ran successfully")
                # Show generated figure files
                print(f"    [Info] Generated figure files:")
                for fmt, path in fig_files.items():
                    if os.path.exists(path):
                        rel_path = os.path.relpath(path, self.paths.tex_dir)
                        print(f"           ✓ {rel_path}")
                    else:
                        rel_path = os.path.relpath(path, self.paths.tex_dir)
                        print(f"           ✗ {rel_path} (not found)")
                return True
            else:
                print(f"    [✗] [Step 3.{fig_name}] Failed: MATLAB error")
                print(f"    {result.stderr[:500] if len(result.stderr) > 500 else result.stderr}")
                return False
                
        except Exception as e:
            print(f"    [✗] [Step 3.{fig_name}] Failed: Exception - {e}")
            return False
            
    def add_figure_placeholder(self, content: str, listing: Dict, index: int) -> str:
        """Add figure placeholder for a MATLAB listing"""
        fig_name = self.generate_figure_name(listing, index)
        latex_path = self.paths.get_latex_figure_path(fig_name)
        
        print(f"\n    [Info] Processing listing {listing['number']} -> {fig_name}")
        
        # Generate figures (run MATLAB)
        success = self.run_matlab_and_generate_figures(listing, fig_name)
        
        # Create LaTeX placeholder
        caption = listing.get('caption', f"Figure {index}")
        label = f"fig:{fig_name}"
        
        placeholder = Config.FIGURE_TEMPLATE.format(
            fig_path=latex_path,
            caption=caption,
            label=label
        )
        
        # Insert placeholder after \end{lstlisting}
        match_obj = listing['match_obj']
        insert_pos = match_obj.end()
        new_content = content[:insert_pos] + placeholder + content[insert_pos:]
        
        return new_content, success
        
    def process(self) -> bool:
        """Main processing function"""
        
        print("=" * 70)
        print("LaTeX Figure Placeholder Generator (Updated Version)")
        print("=" * 70)
        print(f"\n[Input] File: {self.tex_file}")
        print(f"[Input] Skip MATLAB: {self.skip_matlab}")
        print(f"[Input] Dry Run: {self.dry_run}")
        print("\n" + "=" * 70)
        
        # ==========================================
        # Step 1: Read File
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
        # Step 2: Extract MATLAB Listings
        # ==========================================
        print("[Step 2] Starting: Extract MATLAB listings...")
        
        listings = self.extract_matlab_listings(content)
        print(f"  [Info] Found {len(listings)} MATLAB listing(s)")
        
        if len(listings) == 0:
            print("  [✗] No MATLAB listings found.")
            return False
            
        print("[Step 2] Done!\n")
        
        # ==========================================
        # Step 2.5: Create Folders
        # ==========================================
        self.create_folders()
        print("[Step 2.5] Done!\n")
        
        # ==========================================
        # Step 3: Process Each Listing
        # ==========================================
        print("\n[Step 3] Starting: Process each listing...")
        
        successful = []
        failed = []
        
        for i, listing in enumerate(listings, 1):
            fig_name = self.generate_figure_name(listing, i)
            print(f"\n  [{i}/{len(listings)}] [Step 3.{fig_name}] Starting: Processing listing {listing['number']}...")
            
            try:
                new_content, success = self.add_figure_placeholder(content, listing, i)
                
                if success:
                    successful.append(i)
                    content = new_content
                    print(f"    [✓] [Step 3.{fig_name}] Done: Listing {listing['number']} processed successfully")
                else:
                    failed.append(i)
                    print(f"    [✗] [Step 3.{fig_name}] Failed: Listing {listing['number']} processing failed")
                    
            except Exception as e:
                print(f"    [✗] [Step 3.{fig_name}] Failed: Exception - {e}")
                failed.append(i)
                continue
                
        print(f"\n[Step 3] Done!")
        print(f"  [Stats] Successful: {len(successful)}")
        print(f"  [Stats] Failed: {len(failed)}")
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
        
        print(f"\n[Results] Check the following paths:")
        print(f"  [1] Updated LaTeX file: {self.tex_file}")
        print(f"  [2] Generated figures: {self.paths.figs_path}")
        print(f"  [3] MATLAB scripts: {self.paths.mfiles_path}")
        
        print(f"\n[Stats] Summary:")
        print(f"  Total listings: {len(listings)}")
        print(f"  Successful: {len(successful)}")
        print(f"  Failed: {len(failed)}")
        
        if failed:
            print(f"\n[Warning] Failed listings: {failed}")
            
        print("\n" + "=" * 70)
        
        return len(failed) == 0


# ============================================================
# Main Function
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='Add figure placeholders to LaTeX files (Updated for user requirements)'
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
    print("LaTeX Figure Placeholder Generator (Updated)")
    print("Version: 2.3.0.0")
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
