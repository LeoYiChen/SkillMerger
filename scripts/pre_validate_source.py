#!/usr/bin/env python3
"""
Pre-validate LaTeX source file for figure placeholder addition
Version: 2.2.0.3
"""

import re
import sys
from pathlib import Path
from typing import List, Dict

class SourceValidator:
    def __init__(self, tex_file: str):
        self.tex_file = tex_file
        self.errors = []
        self.warnings = []
        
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
        
    def check_labels(self, content: str) -> List[str]:
        """Check for existing figure labels"""
        pattern = r'\\label\{(fig[^\}]+)\}'
        labels = re.findall(pattern, content)
        return labels
        
    def check_figures(self, content: str) -> List[str]:
        """Check for existing figure environments"""
        pattern = r'\\begin\{figure\}(.*?)\\end\{figure\}'
        figures = re.findall(pattern, content, re.DOTALL)
        return figures
        
    def check_graphics(self, content: str) -> List[str]:
        """Check for existing includegraphics"""
        pattern = r'\\includegraphics\[?[^\]]*\]?\{([^}]+)\}'
        graphics = re.findall(pattern, content)
        return graphics
        
    def check_packages(self, content: str) -> Dict[str, bool]:
        """Check for required packages"""
        required = ['graphicx', 'caption', 'float']
        status = {}
        
        for pkg in required:
            pattern = rf'\\usepackage\[?[^\]]*\]?\{{{pkg}\}}'
            status[pkg] = bool(re.search(pattern, content))
            
        return status
        
    def check_matlab_listings(self, content: str) -> int:
        """Count MATLAB listings"""
        pattern = r'\\begin\{lstlisting\}\[.*language=MATLAB.*\](.*?)\\end\{lstlisting\}'
        matches = re.findall(pattern, content, re.DOTALL)
        return len(matches)
        
    def validate(self) -> bool:
        """Run all validation checks"""
        print(f"Validating {self.tex_file}...")
        
        try:
            content = self.read_file()
        except Exception as e:
            self.errors.append(f"Cannot read file: {e}")
            return False
            
        # Check packages
        packages = self.check_packages(content)
        missing_pkgs = [pkg for pkg, installed in packages.items() if not installed]
        
        if missing_pkgs:
            self.warnings.append(f"Missing packages: {missing_pkgs}")
            
        # Check existing labels
        labels = self.check_labels(content)
        if labels:
            print(f"  [Info] Found existing figure labels: {len(labels)}")
            for label in labels[:5]:  # Show first 5
                print(f"    - {label}")
                
        # Check existing figures
        figures = self.check_figures(content)
        if figures:
            print(f"  [Info] Found existing figure environments: {len(figures)}")
            
        # Check existing graphics
        graphics = self.check_graphics(content)
        if graphics:
            print(f"  [Info] Found existing includegraphics: {len(graphics)}")
            
        # Check MATLAB listings
        matlab_count = self.check_matlab_listings(content)
        print(f"  [Info] Found MATLAB listings: {matlab_count}")
        
        if matlab_count == 0:
            self.warnings.append("No MATLAB listings found - MATLAB execution will be skipped")
            
        # Report
        if self.errors:
            print("\n[Errors]")
            for error in self.errors:
                print(f"  - {error}")
                
        if self.warnings:
            print("\n[Warnings]")
            for warning in self.warnings:
                print(f"  - {warning}")
                
        if not self.errors and not self.warnings:
            print("\n[Success] Validation passed - ready to proceed")
            
        return len(self.errors) == 0


def main():
    if len(sys.argv) < 2:
        print("Usage: python pre_validate_source.py <tex_file>")
        sys.exit(1)
        
    validator = SourceValidator(sys.argv[1])
    success = validator.validate()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
