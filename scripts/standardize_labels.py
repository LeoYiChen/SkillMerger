#!/usr/bin/env python3
"""Standardize labels in LaTeX file - Update #2"""

import re
import os
import sys


def extract_chapter_label(content):
    """Extract chapter label from \\chapter{} and \\label{}"""
    chapter_match = re.search(r'\\chapter\{[^}]*\}', content, re.IGNORECASE)
    if not chapter_match:
        return None
    chapter_end = chapter_match.end()
    search_area = content[chapter_end:chapter_end + 2000]
    label_match = re.search(r'\\label\{([^}]*)\}', search_area, re.IGNORECASE)
    if not label_match:
        return None
    chapter_label = label_match.group(1)
    print("  [Info] Found chapter label: " + chapter_label)
    return chapter_label


def standardize_listing_labels(content, chapter_label):
    """Standardize labels in MATLAB lstlisting environments"""
    updated_content = content
    count = 0

    # Find all lstlisting blocks
    pattern = r'\\begin\{lstlisting\}\[([^\]]*?)\](.*?)\\end\{lstlisting\}'
    matches = list(re.finditer(pattern, content, re.DOTALL | re.IGNORECASE))

    print("  [Info] Found " + str(len(matches)) + " lstlisting blocks")

    for match in matches:
        options = match.group(1)

        # Check if this is a MATLAB listing
        if 'language' not in options.lower() or 'matlab' not in options.lower():
            continue

        # Extract label from options
        label_match = re.search(r'label\s*=\s*\{([^}]*)\}', options, re.IGNORECASE)
        if not label_match:
            continue

        current_label = label_match.group(1)

        # Only standardize labels that start with 'chapter_' but don't match the chapter_label
        if not current_label.startswith('chapter_'):
            continue

        # Find the second underscore to get the suffix
        first_us = current_label.find('_')
        if first_us == -1:
            continue
        second_us = current_label.find('_', first_us + 1)
        if second_us == -1:
            continue

        suffix = current_label[second_us:]  # e.g., '_example_neuroComprehensive'
        standardized_label = chapter_label + suffix

        if current_label == standardized_label:
            print("  [Skip] Label already standardized: " + current_label)
            continue

        # Replace the label in the content
        old_label_text = "label={" + current_label + "}"
        new_label_text = "label={" + standardized_label + "}"

        # Also handle label = {  } with spaces
        old_pattern = re.compile(
            r'label\s*=\s*\{' + re.escape(current_label) + r'\}',
            re.IGNORECASE
        )
        updated_content = old_pattern.sub(new_label_text, updated_content)
        count += 1
        print("  [Info] Standardized: " + current_label + " -> " + standardized_label)

    return updated_content, count


def main():
    if len(sys.argv) < 2:
        print("Usage: python standardize_labels.py <tex_file>")
        sys.exit(1)

    tex_file = sys.argv[1]

    if not os.path.exists(tex_file):
        print("Error: File " + tex_file + " not found.")
        sys.exit(1)

    print("[Input] File: " + tex_file)
    print("=" * 70)
    print("Step 1: Read LaTeX file...")

    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    print("  [OK] Read " + str(len(content)) + " characters")

    print("=" * 70)
    print("Step 2: Extract chapter label...")

    chapter_label = extract_chapter_label(content)
    if not chapter_label:
        print("  [FAIL] Could not find chapter label.")
        sys.exit(1)

    print("  [OK] Chapter label: " + chapter_label)

    print("=" * 70)
    print("Step 3: Standardize listing labels...")

    updated_content, count = standardize_listing_labels(content, chapter_label)

    print("  [OK] Standardized " + str(count) + " label(s)")

    if count > 0:
        print("=" * 70)
        print("Step 4: Write updated content back to file...")

        with open(tex_file, 'w', encoding='utf-8') as f:
            f.write(updated_content)

        print("  [OK] File updated successfully")
    else:
        print("=" * 70)
        print("Step 4: No changes needed.")

    print("=" * 70)
    print("[Complete] Label standardization done!")


if __name__ == '__main__':
    main()
