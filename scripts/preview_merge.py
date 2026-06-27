#!/usr/bin/env python3
"""
Real-Time Preview GUI for Skill Merger.

This script provides a graphical interface to preview the merged skill
in real-time as steps are dragged and dropped.

Layout:
  - Full screen width merge panel
  - Merged Skill Preview below merge panel
  - Conflict Resolution below preview

Usage:
    python preview_merge.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import List, Dict, Any
import json


class DraggableListbox(tk.Listbox):
    """A Listbox with drag-and-drop support."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.parent = parent
        self.bind('<Button-1>', self.on_click)
        self.bind('<B1-Motion>', self.on_drag)
        self.bind('<ButtonRelease-1>', self.on_release)
        
        self.drag_start_index = None
        self.drag_item = None
    
    def on_click(self, event):
        """Handle mouse click."""
        self.drag_start_index = self.nearest(event.y)
        self.selection_clear(0, 'end')
        self.selection_set(self.drag_start_index)
    
    def on_drag(self, event):
        """Handle drag motion."""
        pass
    
    def on_release(self, event):
        """Handle mouse release."""
        self.drag_start_index = None


class MergePreviewGUI:
    """GUI for real-time merge preview."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Skill Merger - Real-Time Preview")
        
        # Get screen dimensions and set window to full screen
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{self.screen_width}x{self.screen_height}")
        
        # Data
        self.skill_a_steps = []
        self.skill_b_steps = []
        self.merged_steps = []
        self.conflicts = []  # Track conflicts
        
        self.setup_ui()
        self.load_example_data()
    
    def setup_ui(self):
        """Setup GUI components with full screen width layout."""
        # Title
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(
            title_frame,
            text="Skill Merger - Drag-and-Drop Workflow",
            font=('Arial', 16, 'bold')
        ).pack()
        
        ttk.Label(
            title_frame,
            text="Select steps from Skill A/B and merge them into Skill AB",
            font=('Arial', 10)
        ).pack()
        
        # ===================================================================
        # Merge Panel - Full Width (Top Section)
        # ===================================================================
        merge_panel = ttk.LabelFrame(self.root, text="Merge Panel - Select tree nodes to merge")
        merge_panel.pack(fill='both', expand=False, padx=10, pady=(5, 2))
        
        # Panel width calculation
        panel_width = self.screen_width - 60  # Account for padding
        
        # Create inner frame for the three listboxes
        merge_inner_frame = ttk.Frame(merge_panel)
        merge_inner_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Calculate width for each listbox (roughly equal thirds)
        listbox_width = panel_width // 3 // 7  # Approximate chars per width unit
        
        # Skill A frame
        frame_a = ttk.LabelFrame(merge_inner_frame, text="📄 Skill A Steps")
        frame_a.pack(side='left', fill='both', expand=True, padx=(0, 5))
        
        self.listbox_a = DraggableListbox(
            frame_a,
            width=listbox_width,
            height=15,
            bg='#E3F2FD',
            selectmode='single',
            font=('Courier', 9)
        )
        self.listbox_a.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Skill B frame
        frame_b = ttk.LabelFrame(merge_inner_frame, text="📄 Skill B Steps")
        frame_b.pack(side='left', fill='both', expand=True, padx=5)
        
        self.listbox_b = DraggableListbox(
            frame_b,
            width=listbox_width,
            height=15,
            bg='#FFF3E0',
            selectmode='single',
            font=('Courier', 9)
        )
        self.listbox_b.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Merged Skill AB frame
        frame_ab = ttk.LabelFrame(merge_inner_frame, text="🔀 Merged Skill AB (Drop Zone)")
        frame_ab.pack(side='left', fill='both', expand=True, padx=(5, 0))
        
        self.listbox_ab = DraggableListbox(
            frame_ab,
            width=listbox_width,
            height=15,
            bg='#E8F5E9',
            selectmode='single',
            font=('Courier', 9)
        )
        self.listbox_ab.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Button frame for merge operations
        button_frame = ttk.Frame(merge_panel)
        button_frame.pack(fill='x', padx=5, pady=(0, 5))
        
        # Left side buttons
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side='left')
        
        ttk.Button(
            left_buttons,
            text="▶ Add from Skill A",
            command=self.add_from_a,
            width=18
        ).pack(side='left', padx=2)
        
        ttk.Button(
            left_buttons,
            text="▶ Add from Skill B",
            command=self.add_from_b,
            width=18
        ).pack(side='left', padx=2)
        
        ttk.Button(
            left_buttons,
            text="◀ Remove Selected",
            command=self.remove_from_ab,
            width=18
        ).pack(side='left', padx=2)
        
        # Center buttons
        center_buttons = ttk.Frame(button_frame)
        center_buttons.pack(side='left', padx=20)
        
        ttk.Button(
            center_buttons,
            text="⬆ Move Up",
            command=self.move_up,
            width=14
        ).pack(side='left', padx=2)
        
        ttk.Button(
            center_buttons,
            text="⬇ Move Down",
            command=self.move_down,
            width=14
        ).pack(side='left', padx=2)
        
        # Right side buttons
        right_buttons = ttk.Frame(button_frame)
        right_buttons.pack(side='right')
        
        ttk.Button(
            right_buttons,
            text="🗑 Clear All",
            command=self.clear_all,
            width=14
        ).pack(side='left', padx=2)
        
        ttk.Button(
            right_buttons,
            text="📊 Detect Conflicts",
            command=self.detect_conflicts,
            width=14
        ).pack(side='left', padx=2)
        
        # ===================================================================
        # Merged Skill Preview - Full Width (Middle Section)
        # ===================================================================
        preview_panel = ttk.LabelFrame(self.root, text="📋 Merged Skill Preview")
        preview_panel.pack(fill='both', expand=True, padx=10, pady=(5, 2))
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_panel,
            height=12,
            bg='#F5F5F5',
            font=('Courier', 9),
            wrap='none'
        )
        self.preview_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Configure text tags for formatting
        self.preview_text.tag_configure('header', foreground='#1976D2', font=('Courier', 10, 'bold'))
        self.preview_text.tag_configure('step', foreground='#388E3C', font=('Courier', 9, 'bold'))
        self.preview_text.tag_configure('source', foreground='#F57C00', font=('Courier', 9))
        self.preview_text.tag_configure('workflow', foreground='#7B1FA2', font=('Courier', 9, 'bold'))
        
        # ===================================================================
        # Conflict Resolution - Full Width (Bottom Section)
        # ===================================================================
        conflict_panel = ttk.LabelFrame(self.root, text="⚠️ Conflict Resolution")
        conflict_panel.pack(fill='x', expand=False, padx=10, pady=(5, 10))
        
        # Conflict info frame
        conflict_info_frame = ttk.Frame(conflict_panel)
        conflict_info_frame.pack(fill='x', padx=5, pady=5)
        
        # Conflict status
        self.conflict_status_label = ttk.Label(
            conflict_info_frame,
            text="No conflicts detected",
            font=('Arial', 10),
            foreground='#4CAF50'
        )
        self.conflict_status_label.pack(side='left', padx=5)
        
        # Conflict list
        conflict_list_frame = ttk.Frame(conflict_panel)
        conflict_list_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create treeview for conflicts
        columns = ('conflict_id', 'type', 'description', 'resolution')
        self.conflict_tree = ttk.Treeview(conflict_list_frame, columns=columns, show='tree headings', height=4)
        
        # Configure columns
        self.conflict_tree.heading('#0', text='#')
        self.conflict_tree.heading('conflict_id', text='ID')
        self.conflict_tree.heading('type', text='Type')
        self.conflict_tree.heading('description', text='Description')
        self.conflict_tree.heading('resolution', text='Resolution')
        
        self.conflict_tree.column('#0', width=30)
        self.conflict_tree.column('conflict_id', width=60)
        self.conflict_tree.column('type', width=100)
        self.conflict_tree.column('description', width=400)
        self.conflict_tree.column('resolution', width=150)
        
        # Add scrollbar
        conflict_scroll = ttk.Scrollbar(conflict_list_frame, orient='vertical', command=self.conflict_tree.yview)
        self.conflict_tree.configure(yscrollcommand=conflict_scroll.set)
        
        self.conflict_tree.pack(side='left', fill='both', expand=True)
        conflict_scroll.pack(side='right', fill='y')
        
        # Conflict action buttons
        conflict_buttons_frame = ttk.Frame(conflict_panel)
        conflict_buttons_frame.pack(fill='x', padx=5, pady=(0, 5))
        
        ttk.Button(
            conflict_buttons_frame,
            text="✅ Resolve Selected",
            command=self.resolve_conflict,
            width=18
        ).pack(side='left', padx=2)
        
        ttk.Button(
            conflict_buttons_frame,
            text="🔄 Auto-Resolve All",
            command=self.auto_resolve_all,
            width=18
        ).pack(side='left', padx=2)
        
        ttk.Button(
            conflict_buttons_frame,
            text="❌ Skip Selected",
            command=self.skip_conflict,
            width=18
        ).pack(side='left', padx=2)
        
        # Status bar
        self.status_bar = ttk.Label(
            self.root,
            text="Ready - Double-click or use buttons to add steps",
            relief='sunken',
            anchor='w'
        )
        self.status_bar.pack(side='bottom', fill='x')
        
        # Bind double-click to add
        self.listbox_a.bind('<Double-Button-1>', lambda e: self.add_from_a())
        self.listbox_b.bind('<Double-Button-1>', lambda e: self.add_from_b())
        self.listbox_ab.bind('<Double-Button-1>', lambda e: self.remove_from_ab())
        
        # Update preview on change
        self.listbox_ab.bind('<<ListboxSelect>>', lambda e: self.update_preview())
    
    def load_example_data(self):
        """Load example data for Skill A and Skill B."""
        # Skill A steps
        self.skill_a_steps = [
            'F100*A: Read LaTeX file',
            'F200*A: Extract equations',
            'F300*A: Generate figures',
            'F400*A: Process output',
        ]
        
        # Skill B steps
        self.skill_b_steps = [
            'F100*B: Read MATLAB code',
            'F200*B: Run MATLAB',
            'F300*B: Generate plots',
            'F400*B: Export figures',
            'F500*B: Validate results',
        ]
        
        # Populate listboxes
        for step in self.skill_a_steps:
            self.listbox_a.insert('end', step)
        
        for step in self.skill_b_steps:
            self.listbox_b.insert('end', step)
        
        self.update_status("Example data loaded. Select steps to merge.")
    
    def add_from_a(self):
        """Add selected step from Skill A to merged skill."""
        selection = self.listbox_a.curselection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a step from Skill A")
            return
        
        index = selection[0]
        step = self.listbox_a.get(index)
        
        # Generate new F-number
        new_f_num = f"F{(len(self.merged_steps) + 1) * 100}*AB"
        merged_step = f"{new_f_num} ← {step}"
        
        self.listbox_ab.insert('end', merged_step)
        self.merged_steps.append({
            'f_number': new_f_num,
            'source': 'A',
            'original': step
        })
        
        self.update_preview()
        self.update_status(f"Added from Skill A: {step}")
    
    def add_from_b(self):
        """Add selected step from Skill B to merged skill."""
        selection = self.listbox_b.curselection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a step from Skill B")
            return
        
        index = selection[0]
        step = self.listbox_b.get(index)
        
        # Generate new F-number
        new_f_num = f"F{(len(self.merged_steps) + 1) * 100}*AB"
        merged_step = f"{new_f_num} ← {step}"
        
        self.listbox_ab.insert('end', merged_step)
        self.merged_steps.append({
            'f_number': new_f_num,
            'source': 'B',
            'original': step
        })
        
        self.update_preview()
        self.update_status(f"Added from Skill B: {step}")
    
    def remove_from_ab(self):
        """Remove selected step from merged skill."""
        selection = self.listbox_ab.curselection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a step from Merged Skill AB")
            return
        
        index = selection[0]
        removed_step = self.merged_steps[index]
        self.listbox_ab.delete(index)
        self.merged_steps.pop(index)
        
        # Renumber remaining steps
        self.renumber_merged_steps()
        
        self.update_preview()
        self.update_status(f"Removed: {removed_step['original']}")
    
    def move_up(self):
        """Move selected step up in merged skill."""
        selection = self.listbox_ab.curselection()
        
        if not selection or selection[0] == 0:
            return
        
        index = selection[0]
        
        # Swap items
        item = self.merged_steps.pop(index)
        self.merged_steps.insert(index - 1, item)
        
        # Update listbox
        self.listbox_ab.delete(0, 'end')
        for step in self.merged_steps:
            self.listbox_ab.insert('end', f"{step['f_number']} ← {step['source']}: {step['original']}")
        
        self.listbox_ab.selection_set(index - 1)
        
        self.renumber_merged_steps()
        self.update_preview()
        self.update_status("Moved step up")
    
    def move_down(self):
        """Move selected step down in merged skill."""
        selection = self.listbox_ab.curselection()
        
        if not selection or selection[0] == len(self.merged_steps) - 1:
            return
        
        index = selection[0]
        
        # Swap items
        item = self.merged_steps.pop(index)
        self.merged_steps.insert(index + 1, item)
        
        # Update listbox
        self.listbox_ab.delete(0, 'end')
        for step in self.merged_steps:
            self.listbox_ab.insert('end', f"{step['f_number']} ← {step['source']}: {step['original']}")
        
        self.listbox_ab.selection_set(index + 1)
        
        self.renumber_merged_steps()
        self.update_preview()
        self.update_status("Moved step down")
    
    def renumber_merged_steps(self):
        """Renumber merged steps with correct F-numbers."""
        for i, step in enumerate(self.merged_steps):
            step['f_number'] = f"F{(i + 1) * 100}*AB"
        
        # Update listbox
        self.listbox_ab.delete(0, 'end')
        for step in self.merged_steps:
            self.listbox_ab.insert('end', f"{step['f_number']} ← {step['source']}: {step['original']}")
    
    def clear_all(self):
        """Clear all merged steps."""
        if messagebox.askyesno("Confirm", "Clear all merged steps?"):
            self.listbox_ab.delete(0, 'end')
            self.merged_steps.clear()
            self.conflicts.clear()
            self.update_conflict_tree()
            self.update_preview()
            self.update_status("Cleared all merged steps")
    
    def detect_conflicts(self):
        """Detect potential conflicts in merged steps."""
        self.conflicts.clear()
        
        # Check for duplicate sources
        source_counts = {}
        for step in self.merged_steps:
            source = step['source']
            source_counts[source] = source_counts.get(source, 0) + 1
        
        # Generate conflicts
        conflict_id = 1
        for source, count in source_counts.items():
            if count > 1:
                self.conflicts.append({
                    'id': conflict_id,
                    'type': f'Duplicate {source}',
                    'description': f'Multiple steps from Skill {source} may need ordering review',
                    'resolution': 'Manual review needed',
                    'source': source,
                    'count': count
                })
                conflict_id += 1
        
        # Check for potential overlapping functionality
        for i, step_a in enumerate(self.merged_steps):
            for j, step_b in enumerate(self.merged_steps):
                if i >= j:
                    continue
                
                # Check for similar F-numbers
                f_num_a = step_a['original'].split(':')[0]
                f_num_b = step_b['original'].split(':')[0]
                
                # Similar numbers might indicate overlap
                if f_num_a.replace('*A', '').replace('*B', '') == f_num_b.replace('*A', '').replace('*B', ''):
                    self.conflicts.append({
                        'id': conflict_id,
                        'type': 'Potential Overlap',
                        'description': f'{step_a["original"]} and {step_b["original"]} may have similar functionality',
                        'resolution': 'Check sub-steps',
                        'source': 'A+B',
                        'count': 1
                    })
                    conflict_id += 1
        
        self.update_conflict_tree()
        
        if self.conflicts:
            self.conflict_status_label.config(
                text=f"⚠️ {len(self.conflicts)} conflict(s) detected",
                foreground='#FF9800'
            )
            self.update_status(f"Detected {len(self.conflicts)} potential conflicts")
        else:
            self.conflict_status_label.config(
                text="✅ No conflicts detected",
                foreground='#4CAF50'
            )
            self.update_status("No conflicts found in current merge")
    
    def update_conflict_tree(self):
        """Update the conflict resolution treeview."""
        # Clear existing items
        for item in self.conflict_tree.get_children():
            self.conflict_tree.delete(item)
        
        # Add conflicts
        for conflict in self.conflicts:
            self.conflict_tree.insert(
                '',
                'end',
                text=str(conflict['id']),
                values=(
                    f"C{conflict['id']:03d}",
                    conflict['type'],
                    conflict['description'],
                    conflict['resolution']
                )
            )
    
    def resolve_conflict(self):
        """Resolve selected conflict."""
        selection = self.conflict_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a conflict to resolve")
            return
        
        item = selection[0]
        conflict_id = int(self.conflict_tree.item(item, 'text'))
        
        # Find and remove the conflict
        self.conflicts = [c for c in self.conflicts if c['id'] != conflict_id]
        
        self.update_conflict_tree()
        self.update_conflict_status()
        self.update_status(f"Resolved conflict C{conflict_id:03d}")
    
    def auto_resolve_all(self):
        """Auto-resolve all conflicts."""
        if not self.conflicts:
            messagebox.showinfo("No Conflicts", "There are no conflicts to resolve")
            return
        
        count = len(self.conflicts)
        self.conflicts.clear()
        self.update_conflict_tree()
        self.update_conflict_status()
        self.update_status(f"Auto-resolved {count} conflicts")
    
    def skip_conflict(self):
        """Skip selected conflict without resolving."""
        selection = self.conflict_tree.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a conflict to skip")
            return
        
        item = selection[0]
        conflict_id = int(self.conflict_tree.item(item, 'text'))
        
        self.update_status(f"Skipped conflict C{conflict_id:03d} - will be reviewed later")
    
    def update_conflict_status(self):
        """Update conflict status label."""
        if self.conflicts:
            self.conflict_status_label.config(
                text=f"⚠️ {len(self.conflicts)} conflict(s) remaining",
                foreground='#FF9800'
            )
        else:
            self.conflict_status_label.config(
                text="✅ No conflicts - Ready to merge",
                foreground='#4CAF50'
            )
    
    def update_preview(self):
        """Update preview text with merged skill structure."""
        self.preview_text.delete('1.0', 'end')
        
        preview = {
            'skill_name': 'Skill_AB',
            'version': '1.0.0.0',
            'merged_steps': self.merged_steps,
            'step_count': len(self.merged_steps),
            'source_a_count': sum(1 for s in self.merged_steps if s['source'] == 'A'),
            'source_b_count': sum(1 for s in self.merged_steps if s['source'] == 'B')
        }
        
        # Format preview
        lines = []
        
        # Header
        lines.append("=" * 80)
        lines.append("REAL-TIME PREVIEW: Merged Skill AB")
        lines.append("=" * 80)
        lines.append("")
        
        # Summary
        lines.append(f"Skill Name: {preview['skill_name']}")
        lines.append(f"Version: {preview['version']}")
        lines.append("")
        lines.append(f"Total Steps: {preview['step_count']}")
        lines.append(f"  📄 From Skill A: {preview['source_a_count']} step(s)")
        lines.append(f"  📄 From Skill B: {preview['source_b_count']} step(s)")
        lines.append("")
        
        # Merged Steps Detail
        lines.append("-" * 80)
        lines.append("MERGED STEPS:")
        lines.append("-" * 80)
        
        if not self.merged_steps:
            lines.append("  (No steps merged yet)")
        else:
            for i, step in enumerate(self.merged_steps):
                lines.append(f"  Step {i+1}: {step['f_number']}")
                lines.append(f"    Source: {'📄 Skill A' if step['source'] == 'A' else '📄 Skill B'}")
                lines.append(f"    Original: {step['original']}")
                lines.append("")
        
        # Workflow
        lines.append("-" * 80)
        lines.append("WORKFLOW:")
        lines.append("-" * 80)
        lines.append("")
        lines.append("[Workflow]")
        
        if not self.merged_steps:
            lines.append("  (No workflow defined)")
        else:
            for step in self.merged_steps:
                lines.append(f"  {step['f_number']}  {step['original'].split(':')[1].strip()}")
        
        lines.append("")
        lines.append("[End]")
        lines.append("")
        lines.append("=" * 80)
        
        # Insert formatted text
        self.preview_text.insert('1.0', '\n'.join(lines))
        
        # Auto-detect conflicts if there are steps
        if self.merged_steps:
            self.detect_conflicts()
    
    def update_status(self, message: str):
        """Update status bar."""
        self.status_bar.config(text=f"  {message}")
    
    def generate_output(self):
        """Generate output files."""
        if not self.merged_steps:
            messagebox.showwarning("No Data", "No merged steps to generate")
            return
        
        output = {
            'skill_name': 'Skill_AB',
            'version': '1.0.0.0',
            'steps': self.merged_steps,
            'conflicts': self.conflicts
        }
        
        # Save to JSON
        with open('merged_skill.json', 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        messagebox.showinfo("Success", "Generated merged_skill.json")


def main():
    root = tk.Tk()
    app = MergePreviewGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
