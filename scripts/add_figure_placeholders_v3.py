#!/usr/bin/env python3
"""
LaTeX Figure Placeholder Generator - Updated for User Requirements
Version: 2.5.0.0

Functional Code System (F Codes):
  F1001 = Read LaTeX file with encoding detection
  F1002 = Fix GB2312/GBK double-encoding mojibake
  F2001 = Extract chapter label from \chapter{} and \label{}
  F2002 = Extract MATLAB listings from lstlisting environments
  F2003 = Standardize lstlisting labels to chapter_XXX prefix
  F3001 = Create/check output folders (figsXXX/ and mfilesXXX/)
  F3002 = Pre-check existing figure/mfile files (skip if exist)
  F3003 = Generate figure file names (figC0307_01_label format)
  F3004 = Run MATLAB to generate figures (PNG/JPG/EPS/FIG, 600 DPI)
  F3005 = MATLAB memory cleanup (clear all; close all; home;)
  F3006 = Auto-fix MATLAB errors (4 categories, 3 retry attempts)
  F3007 = Insert figure placeholders into LaTeX
  F4001 = Write updated LaTeX file to disk
  F5001 = Scan for NotebookLM diagram prompts
  F5002 = Generate TikZ diagram placeholders
  F6001 = PathManager - path and naming utilities
  F6002 = StatusManager - step status file writer
  F6003 = Config - global settings and templates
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
# Configuration [F6003]
# ============================================================

class Config:
    """Configuration for file naming and paths [F6003]"""
    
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
    """Manage file paths and naming conventions [F6001]"""
    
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
    """Manage status files for each step [F6002]"""
    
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
    """Add figure placeholders to LaTeX file (v2.5.0.0 - F Code System)"""
    
    def __init__(self, tex_file: str, matlab_path: str = "matlab", 
                 skip_matlab: bool = False, dry_run: bool = False):
        self.tex_file = tex_file
        self.matlab_path = matlab_path
        self.skip_matlab = skip_matlab
        self.dry_run = dry_run
        
        # Initialize path manager
        self.paths = PathManager(tex_file)
        self.status = StatusManager(tex_file)
        
        print(f"  [F6001] Chapter code: {self.paths.chapter_code}")
        print(f"  [F6001] Chapter name: {self.paths.chapter_name}")
        print(f"  [F6001] Figs folder: {self.paths.figs_folder}")
        print(f"  [F6001] MFiles folder: {self.paths.mfiles_folder}")
        print(f"  [F6001] Relative path: {self.paths.relative_path}")
        
    def read_file(self) -> str:
        """Read LaTeX file with encoding detection [F1001]"""
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(self.tex_file, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"  [F1001] File read with {encoding} encoding")
                return content
            except UnicodeDecodeError:
                continue
                
        raise Exception("Could not read file with any encoding")
        
    def write_file(self, content: str):
        """Write updated content back to file"""
        with open(self.tex_file, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def fix_encoding(self, content: str) -> Tuple[str, int]:
        """Fix GB2312/GBK double-encoding artifacts [F1002].
        
        When a file was originally in GB2312/GBK encoding and was incorrectly
        converted to UTF-8 by treating the GBK bytes as Latin-1/CP1252 and then
        re-encoding to UTF-8, the result contains corrupted characters.
        
        This method replaces known double-encoded patterns with their correct
        Unicode characters.
        
        Returns:
            Tuple of (fixed_content, number_of_fixes_applied)
        """
        # Complete fix map for GB2312/GBK double-encoding artifacts
        # Pattern: original UTF-8 bytes -> decoded as Latin-1 -> re-encoded as UTF-8
        fix_map = {
            # Punctuation
            '\u00a1\u00aa': '\u2014',   # ¡ª -> — (em dash)
            '\u00a1\u00af': '\u2019',   # ¡¯ -> ' (right single quote)
            '\u00a1\u00b0': '\u201c',   # ¡° -> " (left double quote)
            '\u00a1\u00b1': '\u201d',   # ¡± -> " (right double quote)
            '\u00a8C': '\u2013',         # ¨C -> – (en dash)
            '\u00a1\u00c0': '\u00b1',   # ¡À -> ± (plus-minus)
            '\u00a1\u00cc': '\u221a',   # ¡Ì -> √ (square root)
            '\u00a1\u00e3': '\u00b0',   # ¡ã -> ° (degree sign)
            
            # Accented Latin
            '\u00a8\u00a6': '\u00e9',   # ¨¦ -> é (e-acute)
            
            # Greek letters
            '\u00a6\u00c1': '\u03b1',   # ¦Á -> α (alpha)
            '\u00a6\u00c2': '\u03b2',   # ¦Â -> β (beta)
            '\u00a6\u00c3': '\u03b3',   # ¦Ã -> γ (gamma)
            '\u00a6\u00c5': '\u03b4',   # ¦Å -> δ (delta)
            '\u00a6\u00cb': '\u03bb',   # ¦Ë -> λ (lambda)
            '\u00a6\u00cc': '\u03bc',   # ¦Ì -> μ (mu)
            '\u00a6\u00c0': '\u03c0',   # ¦À -> π (pi)
            '\u00a6\u00c4': '\u03c3',   # ¦Ä -> σ (sigma)
            '\u00a6\u00d0': '\u03b8',   # ¦Ð -> θ (theta)
            '\u00a6\u00d2': '\u03c6',   # ¦Ò -> φ (phi)
        }
        
        fixed = content
        total_fixed = 0
        fixes_detail = []
        
        for broken, correct in fix_map.items():
            count = fixed.count(broken)
            if count > 0:
                fixed = fixed.replace(broken, correct)
                total_fixed += count
                fixes_detail.append(f"  '{broken}' -> '{correct}' ({count}x)")
        
        if total_fixed > 0:
            print(f"  [F1002] Encoding fixes applied: {total_fixed}")
            for detail in fixes_detail:
                print(f"    {detail}")
        else:
            print(f"  [F1002] No encoding issues found")
        
        return fixed, total_fixed
    
    def extract_chapter_label(self, content: str) -> str:
        """Extract chapter label from \\chapter{} and \\label{}"""
        # Find \\chapter{}
        chapter_match = re.search(r'\\chapter\{[^}]*\}', content, re.IGNORECASE)
        if not chapter_match:
            default_label = f"chapter_{self.paths.chapter_code}"
            print(f"  [F2001] Warning: Could not find \\chapter{{}}. Using default: {default_label}")
            return default_label
        
        # Find \\label{} after \\chapter{}
        chapter_end = chapter_match.end()
        search_area = content[chapter_end:chapter_end+2000]
        
        label_match = re.search(r'\\label\{([^}]*)\}', search_area, re.IGNORECASE)
        if not label_match:
            default_label = f"chapter_{self.paths.chapter_code}"
            print(f"  [F2001] Warning: Could not find \\label{{}} after \\chapter{{}}. Using default: {default_label}")
            return default_label
            
        chapter_label = label_match.group(1)
        print(f"  [F2001] Found chapter label: {chapter_label}")
        return chapter_label
            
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
                
                # Standardize label if chapter_label is provided [F2003]
                if chapter_label and label.startswith('chapter_'):
                    # Find the second underscore to extract the suffix
                    first_underscore = label.find('_')
                    if first_underscore != -1:
                        second_underscore = label.find('_', first_underscore + 1)
                        if second_underscore != -1:
                            suffix = label[second_underscore:]  # e.g., '_example_neuroComprehensive'
                            standardized_label = chapter_label + suffix
                            print(f"    [F2003] Standardized label: {label} -> {standardized_label}")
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
        """Create figs and mfiles folders if they don't exist [F3001-F3002]"""
        print(f"\n  [Step 2.5] Checking folders...  [F3001-F3002]")
        
        # Check and create figs folder [F3001]
        if not os.path.exists(self.paths.figs_path):
            print(f"    [F3001] Creating figs folder: {self.paths.figs_folder}")
            os.makedirs(self.paths.figs_path, exist_ok=True)
        else:
            print(f"    [F3001] Figs folder already exists")
            
        # Check and create mfiles folder [F3001]
        if not os.path.exists(self.paths.mfiles_path):
            print(f"    [F3001] Creating mfiles folder: {self.paths.mfiles_folder}")
            os.makedirs(self.paths.mfiles_path, exist_ok=True)
        else:
            print(f"    [F3001] MFiles folder already exists")
            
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
        print(f"    [F6002] Step 2.5 status saved")
        
    def generate_figure_name(self, listing: Dict, index: int) -> str:
        """Generate figure name based on chapter code, index, and chapter suffix
        
        Format: figC0306_05_chapter_AIBHS_MATLABexample_02 (chapter_code + index + listing_label)
        """
        # Get label from listing (e.g., "chapter_AIBHS_MATLABexample_02")
        label = listing.get('label', f"listing_{index:02d}")
        
        # Sanitize label for filename (replace spaces and special chars with underscores)
        label_clean = re.sub(r'[^a-zA-Z0-9_]', '_', label)
        # Remove consecutive underscores
        label_clean = re.sub(r'_+', '_', label_clean)
        # Remove leading/trailing underscores
        label_clean = label_clean.strip('_')
        
        # Format: figC0306_05_chapter_AIBHS_MATLABexample_02
        return f"fig{self.paths.chapter_code}_{index:02d}_{label_clean}"
        
    def fix_matlab_errors(self, code: str, error_msg: str) -> Tuple[str, List[str]]:
        """Attempt to fix common MATLAB errors [F3006].
        
        Returns:
            Tuple of (fixed_code, list_of_fixes_applied)
        """
        fixes = []
        fixed_code = code
        error_lower = error_msg.lower()
        
        # Category 1: Missing Data Files [F3006-Cat1]
        # Detection: "file not found", "cannot open", "no such file"
        if any(kw in error_lower for kw in ['file not found', 'cannot open', 'no such file', 'unable to read', 'unable to load']):
            # Extract filename from error message
            file_match = re.search(r"['\"]([^'\"]+\.(mat|csv|xlsx|dat|txt))['\"]", error_msg, re.IGNORECASE)
            if file_match:
                missing_file = file_match.group(1)
                ext = file_match.group(2).lower()
                # Generate synthetic data loading code
                if ext == 'mat':
                    fix_code = f"""% Auto-fix: Generate synthetic data for {missing_file}
if ~exist('{missing_file}', 'file')
    rng(42);  % Reproducible results
    synth_X = randn(100, 10);
    synth_y = randn(100, 1);
    save('{missing_file}', 'synth_X', 'synth_y');
end
"""
                elif ext == 'csv':
                    fix_code = f"""% Auto-fix: Generate synthetic data for {missing_file}
if ~exist('{missing_file}', 'file')
    rng(42);
    synth_data = randn(100, 5);
    writematrix(synth_data, '{missing_file}');
end
"""
                else:
                    fix_code = f"""% Auto-fix: Generate placeholder for {missing_file}
if ~exist('{missing_file}', 'file')
    warning('File {missing_file} not found, using synthetic data');
end
"""
                fixed_code = fix_code + fixed_code
                fixes.append(f"[F3006-Cat1] Generated synthetic data for {missing_file}")
        
        # Category 2: Undefined Variable / Unrecognized Function [F3006-Cat2]
        # Detection: "undefined variable", "unrecognized function"
        if any(kw in error_lower for kw in ['undefined variable', 'unrecognized function', 'undefined function', 'not found in the current workspace']):
            # Try to extract the variable name
            var_match = re.search(r"['\"]?(\w+)['\"]?\s+(?:is undefined|not found|unrecognized)", error_msg, re.IGNORECASE)
            if not var_match:
                var_match = re.search(r"undefined (?:variable|function) ['\"]?(\w+?)['\"]?", error_msg, re.IGNORECASE)
            if var_match:
                var_name = var_match.group(1)
                # Skip common MATLAB builtins
                builtins = {'plot', 'figure', 'subplot', 'title', 'xlabel', 'ylabel', 'legend', 
                           'grid', 'hold', 'close', 'clear', 'clc', 'disp', 'fprintf', 'sprintf',
                           'rand', 'randn', 'zeros', 'ones', 'eye', 'size', 'length', 'numel',
                           'sin', 'cos', 'tan', 'exp', 'log', 'sqrt', 'abs', 'max', 'min', 'mean', 'std'}
                if var_name not in builtins:
                    fix_code = f"""% Auto-fix: Initialize undefined variable '{var_name}'
if ~exist('{var_name}', 'var')
    {var_name} = [];  % TODO: Initialize with appropriate value
end
"""
                    fixed_code = fix_code + fixed_code
                    fixes.append(f"[F3006-Cat2] Initialized undefined variable '{var_name}'")
        
        # Category 3: Function Definitions in Scripts [F3006-Cat3]
        # Detection: "function definition", "cannot be defined in script"
        if any(kw in error_lower for kw in ['function definition', 'cannot be defined in script', 
                                             'functions can only be defined in', 'nested functions']):
            # Move function definitions to end of script (MATLAB R2016b+)
            func_pattern = r'^(function\s+.+?\s*=\s*.+?\s*\(.*?\).*?)$'
            func_lines = []
            remaining_lines = []
            
            for line in fixed_code.split('\n'):
                if re.match(func_pattern, line.strip()):
                    func_lines.append(line)
                else:
                    remaining_lines.append(line)
            
            if func_lines:
                # Add separator and functions at end
                separator = '\n%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n% Local Functions (Auto-fix: moved to end for script compatibility)\n%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\n'
                fixed_code = '\n'.join(remaining_lines) + separator + '\n'.join(func_lines)
                fixes.append(f"[F3006-Cat3] Moved {len(func_lines)} function definition(s) to end of script")
        
        # Category 4: Other Common Errors
        # Missing 'end' statements
        if 'end' in error_lower and ('missing' in error_lower or 'expected' in error_lower or 'mismatched' in error_lower):
            # Count keywords that need 'end'
            for_kw = len(re.findall(r'\bfor\b', fixed_code))
            while_kw = len(re.findall(r'\bwhile\b', fixed_code))
            if_kw = len(re.findall(r'\bif\b', fixed_code))
            switch_kw = len(re.findall(r'\bswitch\b', fixed_code))
            try_kw = len(re.findall(r'\btry\b', fixed_code))
            function_kw = len(re.findall(r'\bfunction\b', fixed_code))
            end_kw = len(re.findall(r'\bend\b', fixed_code))
            
            expected_ends = for_kw + while_kw + if_kw + switch_kw + try_kw + function_kw
            missing_ends = expected_ends - end_kw
            
            if missing_ends > 0:
                fixed_code = fixed_code + '\n' + '\n'.join(['end'] * missing_ends) + '\n'
                fixes.append(f"[F3006-Cat4] Added {missing_ends} missing 'end' statement(s)")
        
        # String concatenation with + (should use strcat in MATLAB)
        if 'concatenation' in error_lower or 'operator' in error_lower:
            # Replace string + with strcat (heuristic: only when both sides look like strings)
            fixed_code_new = re.sub(r"'([^']*)'\s*\+\s*'([^']*)'", r"strcat('\1', '\2')", fixed_code)
            if fixed_code_new != fixed_code:
                fixed_code = fixed_code_new
                fixes.append("[F3006-Cat4] Replaced string + with strcat()")
        
        # Always add clear/close at beginning if not present [F3005]
        if not re.search(r'\bclear\s+all\b', fixed_code[:200]):
            fixed_code = 'clear all; close all; clc;\n' + fixed_code
            fixes.append("[F3006-Cat4] Added clear all; close all; clc; at beginning")
        
        return fixed_code, fixes
    
    def run_matlab_and_generate_figures(self, listing: Dict, fig_name: str) -> bool:
        """Run MATLAB code and generate figures in multiple formats [F3003-F3005]
        
        Includes automatic error fixing [F3006] with up to 3 retry attempts.
        """
        max_attempts = 3
        current_code = listing['code']
        
        if self.skip_matlab or self.dry_run:
            print(f"    [F3004] Skipping MATLAB execution (skip_matlab={self.skip_matlab}, dry_run={self.dry_run})")
            return True
            
        print(f"    [Step 3.{fig_name}] Starting: Generate figures for {fig_name}...  [F3003]")
        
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
            print(f"    [F3002] [Step 3.{fig_name}] All figure files already exist, skipping MATLAB execution")
            print(f"    [F3002] Generated figure files:")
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
        
        # Show figure generation status [F3004]
        print(f"    [F3004] Figure files to be generated:")
        for fmt, path in fig_files.items():
            rel_path = os.path.relpath(path, self.paths.tex_dir)
            print(f"           - {rel_path}")
        
        # Write MATLAB script
        with open(m_file, 'w', encoding='utf-8') as f:
            f.write(matlab_code)
        print(f"    [F3004] Saved MATLAB script: {os.path.basename(m_file)}")
        
        # Run MATLAB
        cmd = [
            self.matlab_path,
            '-batch',
            f"run('{m_file}')",
            '-nosplash',
            '-nodesktop'
        ]
        
        for attempt in range(1, max_attempts + 1):
            # Update the MATLAB code in the script if we're retrying with fixes
            if attempt > 1:
                matlab_code = f"""% Auto-generated MATLAB script for {fig_name}
% From: {os.path.basename(self.tex_file)}
% Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
% Attempt: {attempt}/{max_attempts}

% Clear memory before running
clear all;
close all;
home;

% Change to tex directory
cd '{self.paths.tex_dir}';

% User's MATLAB code
{current_code}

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
                # Write updated MATLAB script
                with open(m_file, 'w', encoding='utf-8') as f:
                    f.write(matlab_code)
                print(f"    [Info] Retry attempt {attempt}/{max_attempts} with fixed code")
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print(f"    [✓] [Step 3.{fig_name}] Done: MATLAB ran successfully (attempt {attempt})  [F3004]")
                    # Show generated figure files
                    print(f"    [F3004] Generated figure files:")
                    for fmt, path in fig_files.items():
                        if os.path.exists(path):
                            rel_path = os.path.relpath(path, self.paths.tex_dir)
                            print(f"           ✓ {rel_path}")
                        else:
                            rel_path = os.path.relpath(path, self.paths.tex_dir)
                            print(f"           ✗ {rel_path} (not found)")
                    return True
                else:
                    error_msg = result.stderr[:500] if len(result.stderr) > 500 else result.stderr
                    print(f"    [✗] [Step 3.{fig_name}] Failed (attempt {attempt}/{max_attempts}): MATLAB error  [F3006]")
                    print(f"    {error_msg}")
                    
                    # Try to auto-fix the error [F3006]
                    if attempt < max_attempts:
                        fixed_code, fixes = self.fix_matlab_errors(current_code, error_msg)
                        if fixes:
                            current_code = fixed_code
                            print(f"    [F3006] Applied {len(fixes)} fix(es):")
                            for fix in fixes:
                                print(f"      - {fix}")
                        else:
                            print(f"    [F3006] No automatic fix available for this error")
                            break
                    
            except Exception as e:
                print(f"    [✗] [Step 3.{fig_name}] Failed (attempt {attempt}/{max_attempts}): Exception - {e}  [F3004]")
                break
                
        return False
            
    def add_figure_placeholder(self, content: str, listing: Dict, index: int) -> str:
        """Add figure placeholder for a MATLAB listing"""
        fig_name = self.generate_figure_name(listing, index)
        latex_path = self.paths.get_latex_figure_path(fig_name)
        
        print(f"\n    [F3003] Processing listing {listing['number']} -> {fig_name}")
        
        # Generate figures (run MATLAB)
        success = self.run_matlab_and_generate_figures(listing, fig_name)
        
        # Create LaTeX placeholder [F3007]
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
        
        print(f"    [F3007] Figure placeholder inserted for {fig_name}")
        
        return new_content, success
        
    def generate_diagrams(self, content: str) -> int:
        """Step 5: Generate diagram placeholders from NotebookLM prompts [F5001-F5002].
        
        Scans LaTeX content for NotebookLM diagram prompts and creates
        TikZ diagram placeholder environments. Supports two prompt formats:
        
        1. Explicit prompts: \\textbf{NotebookLM.} Create a diagram showing...
        2. Comment prompts: % NotebookLM: Create a diagram showing...
        
        Also scans for section/chapter headings to suggest conceptual diagrams
        (system architecture, workflow, data flow) where no MATLAB figure exists.
        
        Returns:
            Number of diagram placeholders generated
        """
        print("\n[Step 5] Starting: Generate diagram placeholders...  [F5001-F5002]")
        
        diagrams_generated = 0
        
        # Pattern 1: \textbf{NotebookLM.} ... prompts
        nb_prompt_pattern = r'\\textbf\{NotebookLM[.:]?\}\s*(.*?)(?=\n\n|\\\\|\\begin|\\end|\\section|\\chapter|$)'
        nb_matches = list(re.finditer(nb_prompt_pattern, content, re.IGNORECASE | re.DOTALL))
        
        # Pattern 2: % NotebookLM: ... comment prompts
        comment_prompt_pattern = r'%\s*NotebookLM[.:]?\s*(.*?)(?=\n)'
        comment_matches = list(re.finditer(comment_prompt_pattern, content, re.IGNORECASE))
        
        # Pattern 3: % Diagram: ... comment prompts (shorthand)
        diagram_comment_pattern = r'%\s*Diagram:\s*(.*?)(?=\n)'
        diagram_comment_matches = list(re.finditer(diagram_comment_pattern, content, re.IGNORECASE))
        
        total_prompts = len(nb_matches) + len(comment_matches) + len(diagram_comment_matches)
        
        if total_prompts == 0:
            print("  [F5001] No NotebookLM/diagram prompts found in content")
            print("  [F5001] Tip: Add prompts using one of these formats:")
            print("         \\textbf{NotebookLM.} Create a white background system architecture diagram...")
            print("         % NotebookLM: Create a workflow diagram showing...")
            print("         % Diagram: Data flow for portfolio optimization")
            print("[Step 5] Done! (0 diagrams)  [F5001]\n")
            return 0
        
        print(f"  [F5001] Found {total_prompts} diagram prompt(s):")
        print(f"         - \\textbf{{NotebookLM}} prompts: {len(nb_matches)}")
        print(f"         - % NotebookLM: prompts: {len(comment_matches)}")
        print(f"         - % Diagram: prompts: {len(diagram_comment_matches)}")
        
        # Process each prompt and generate TikZ placeholder
        all_matches = []
        for m in nb_matches:
            all_matches.append(('notebooklm', m))
        for m in comment_matches:
            all_matches.append(('comment', m))
        for m in diagram_comment_matches:
            all_matches.append(('diagram_comment', m))
        
        for idx, (prompt_type, match) in enumerate(all_matches, 1):
            prompt_text = match.group(1).strip()
            # Truncate long prompts for display
            display_text = prompt_text[:100] + '...' if len(prompt_text) > 100 else prompt_text
            print(f"\n  [{idx}/{total_prompts}] [F5002] Processing: {display_text}")
            
            # Generate diagram name
            diagram_name = f"diagram_{self.paths.chapter_code}_{idx:02d}"
            
            # Generate TikZ placeholder
            # Sanitize prompt for LaTeX comment
            safe_prompt = prompt_text.replace('%', '\\%').replace('{', '\\{').replace('}', '\\}').replace('&', '\\&')
            
            tikz_placeholder = f"""\n% --- Diagram placeholder ({prompt_type}) ---
% NotebookLM prompt: {safe_prompt}
% To generate: Use NotebookLM or springer-latex-chapter-add-diagram skill
% Then replace this placeholder with the actual TikZ diagram
\\begin{{figure}}[htbp]
    \\centering
    \\begin{{tikzpicture}}
        % Placeholder: {safe_prompt}
        \\node[draw, rounded corners, minimum width=10cm, minimum height=5cm, 
              fill=white, align=center, font=\\small\n              ] {{\\textit{{Diagram: {safe_prompt[:80]}{'...' if len(safe_prompt) > 80 else ''}}}\\\\
              \\text{{\\tiny [Generate with NotebookLM / springer-latex-chapter-add-diagram]}}}};
    \\end{{tikzpicture}}
    \\caption{{{safe_prompt[:60]}{'...' if len(safe_prompt) > 60 else ''}}}
    \\label{{fig:{diagram_name}}}
\\end{{figure}}
% --- End diagram placeholder ---\n"""
            
            # Insert placeholder after the prompt line [F5002]
            insert_pos = match.end()
            content = content[:insert_pos] + tikz_placeholder + content[insert_pos:]
            diagrams_generated += 1
            print(f"    [F5002] Generated diagram placeholder: {diagram_name}")
        
        # Save Step 5 status
        status = {
            'Total Prompts': total_prompts,
            'Diagrams Generated': diagrams_generated,
            'Prompt Types': {
                'NotebookLM (\\textbf)': len(nb_matches),
                'NotebookLM (comment)': len(comment_matches),
                'Diagram (comment)': len(diagram_comment_matches)
            }
        }
        self.status.save_status("05", status)
        
        print(f"\n[Step 5] Done! ({diagrams_generated} diagram(s) generated)  [F5001-F5002]\n")
        return diagrams_generated
    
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
        print("\n[Step 1] Starting: Read LaTeX file...  [F1001]")
        
        try:
            content = self.read_file()
            print(f"  [F1001] File read successfully ({len(content)} characters)")
        except Exception as e:
            print(f"  [✗] [F1001] Error reading file: {e}")
            return False
            
        print("[Step 1] Done!  [F1001 ✓]\n")
        
        # ==========================================
        # Step 1.5: Fix Encoding Issues
        # ==========================================
        print("[Step 1.5] Starting: Fix encoding issues...  [F1002]")
        
        content, fix_count = self.fix_encoding(content)
        
        if fix_count > 0:
            print(f"  [F1002] Fixed {fix_count} encoding issues")
        else:
            print(f"  [F1002] No encoding issues found")
            
        print("[Step 1.5] Done!  [F1002 ✓]\n")
        
        # ==========================================
        # Step 2: Extract Chapter Label & MATLAB Listings
        # ==========================================
        print("[Step 2] Starting: Extract chapter label and MATLAB listings...  [F2001-F2004]")
        
        # Extract chapter label first [F2001]
        chapter_label = self.extract_chapter_label(content)
        
        # Pass chapter_label to standardize listing labels [F2002-F2003]
        listings = self.extract_matlab_listings(content, chapter_label=chapter_label)
        print(f"  [F2002] Found {len(listings)} MATLAB listing(s)")
        
        if len(listings) == 0:
            print("  [F2002] Warning: No MATLAB listings found. Skipping Step 3.")
            # Continue to Step 5 (diagrams) even without MATLAB listings
            
        print("[Step 2] Done!  [F2001-F2004 ✓]\n")
        
        # ==========================================
        # Step 2.5: Create Folders
        # ==========================================
        self.create_folders()
        print("[Step 2.5] Done!  [F3001-F3002 ✓]\n")
        
        # ==========================================
        # Step 3: Process Each Listing (with auto-fix)
        # ==========================================
        successful = []
        failed = []
        
        if listings:
            print("\n[Step 3] Starting: Process each listing (with auto-fix on failure)...  [F3003-F3007]")
            
            for i, listing in enumerate(listings, 1):
                fig_name = self.generate_figure_name(listing, i)
                print(f"\n  [{i}/{len(listings)}] [Step 3.{fig_name}] Starting: Processing listing {listing['number']}...  [F3003]")
                
                try:
                    new_content, success = self.add_figure_placeholder(content, listing, i)
                    
                    if success:
                        successful.append(i)
                        content = new_content
                        print(f"    [✓] [Step 3.{fig_name}] Done: Listing {listing['number']} processed successfully  [F3007 ✓]")
                    else:
                        failed.append(i)
                        print(f"    [✗] [Step 3.{fig_name}] Failed: Listing {listing['number']} processing failed  [F3006]")
                        
                except Exception as e:
                    print(f"    [✗] [Step 3.{fig_name}] Failed: Exception - {e}  [F3004]")
                    failed.append(i)
                    continue
                    
            print(f"\n[Step 3] Done!  [F3003-F3007 ✓]")
            print(f"  [Stats] Successful: {len(successful)}")
            print(f"  [Stats] Failed: {len(failed)}")
        else:
            print("\n[Step 3] Skipped (no MATLAB listings found)  [F2002: 0 listings]")
            
        print("\n" + "=" * 70)
        
        # ==========================================
        # Step 4: Write Output File
        # ==========================================
        print("\n[Step 4] Starting: Write output file...  [F4001]")
        
        if self.dry_run:
            print("  [F4001] Dry run mode - skipping file write")
            print("[Step 4] Done! (Dry Run)  [F4001 ✓]\n")
        else:
            try:
                self.write_file(content)
                print(f"  [F4001] File updated: {self.tex_file}")
                print("[Step 4] Done!  [F4001 ✓]\n")
            except Exception as e:
                print(f"  [✗] [F4001] Error writing file: {e}")
                return False
            
        # ==========================================
        # Step 5: Generate Diagrams
        # ==========================================
        diagram_count = self.generate_diagrams(content)
        
        # ==========================================
        # Final Summary
        # ==========================================
        print("=" * 70)
        print("[Complete] All Steps Done!  [F1001-F5002 ✓]")
        print("=" * 70)
        
        print(f"\n[Results] Check the following paths:")
        print(f"  [1] Updated LaTeX file: {self.tex_file}")
        print(f"  [2] Generated figures: {self.paths.figs_path}")
        print(f"  [3] MATLAB scripts: {self.paths.mfiles_path}")
        
        print(f"\n[Stats] Summary:")
        print(f"  Total listings: {len(listings)}")
        print(f"  Successful: {len(successful)}")
        print(f"  Failed: {len(failed)}")
        print(f"  Diagrams generated: {diagram_count}")
        
        if failed:
            print(f"\n[Warning] Failed listings: {failed}")
            
        print("\n" + "=" * 70)
        
        # Return True if all listings succeeded (or no listings) and diagrams were generated
        if listings:
            return len(failed) == 0
        else:
            return True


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
    print("Version: 2.5.0.0")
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
