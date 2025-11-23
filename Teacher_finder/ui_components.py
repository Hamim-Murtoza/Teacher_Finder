"""
UI Components Module
Contains reusable UI components for the Teacher Information System
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import subprocess
from config import COLORS, FONTS, DB_FILE


class UIComponents:
    """Reusable UI components"""
    
    @staticmethod
    def center_window(window):
        """Center a window on screen"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')
    
    @staticmethod
    def create_label(parent, text, font_key='normal', color_key='text_dark', bg='white', **kwargs):
        """Create a styled label"""
        return tk.Label(
            parent,
            text=text,
            font=FONTS[font_key],
            fg=COLORS[color_key],
            bg=bg,
            **kwargs
        )
    
    @staticmethod
    def create_button(parent, text, command, color_key='info', font_key='button', **kwargs):
        """Create a styled button"""
        return tk.Button(
            parent,
            text=text,
            font=FONTS[font_key],
            bg=COLORS[color_key],
            fg=COLORS['white'],
            cursor='hand2',
            command=command,
            **kwargs
        )
    
    @staticmethod
    def create_entry(parent, font_key='normal', **kwargs):
        """Create a styled entry"""
        return tk.Entry(
            parent,
            font=FONTS[font_key],
            **kwargs
        )
    
    @staticmethod
    def create_scrolled_text(parent, font_key='monospace', **kwargs):
        """Create a scrolled text widget"""
        return scrolledtext.ScrolledText(
            parent,
            font=FONTS[font_key],
            wrap=tk.WORD,
            **kwargs
        )
    
    @staticmethod
    def create_treeview(parent, columns, headings, column_widths):
        """Create a treeview with scrollbars"""
        # Frame for treeview and scrollbars
        frame = tk.Frame(parent, bg='white')
        
        # Scrollbars
        scroll_y = tk.Scrollbar(frame)
        scroll_y.pack(side='right', fill='y')
        
        scroll_x = tk.Scrollbar(frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')
        
        # Treeview
        tree = ttk.Treeview(
            frame,
            columns=columns,
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)
        
        # Configure columns
        for col, heading, width in zip(columns, headings, column_widths):
            tree.heading(col, text=heading)
            tree.column(col, width=width)
        
        tree.pack(fill='both', expand=True)
        
        return frame, tree
    
    @staticmethod
    def show_database_info_text(db_manager):
        """Generate database information text"""
        info = db_manager.get_database_info()
        
        return f"""
DATABASE LOCATION:
{info['path']}

DATABASE STATISTICS:
• Total Teachers: {info['teacher_count']}
• Total Admin Accounts: {info['admin_count']}
• Database Size: {info['size_kb']} KB ({info['size_bytes']:,} bytes)

DATABASE TYPE:
SQLite 3 - Relational Database

STORAGE LOCATION:
The database is stored in the project's 'TeacherFinder' folder:
• Easy to find and backup
• Located with your project files
• Portable - move the project, database moves with it
• Simple file-based storage

HOW IT WORKS:
1. All teacher data is stored in SQLite tables
2. Changes are saved automatically with transactions
3. Data is persistent across application restarts
4. The database file can be backed up easily

BACKUP YOUR DATA:
To backup: Copy the 'TeacherFinder' folder to a safe location
To restore: Copy the folder back to the project directory
You can also use the "Open Database Folder" button below
        """
    
    @staticmethod
    def open_database_folder():
        """Open the folder containing the database"""
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['explorer', '/select,', DB_FILE])
            elif os.name == 'posix':  # macOS/Linux
                import sys
                subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', os.path.dirname(DB_FILE)])
            return True, "Database folder opened!"
        except Exception as e:
            return False, f"Could not open folder:\n{e}"
    
    @staticmethod
    def copy_path_to_clipboard(window):
        """Copy database path to clipboard"""
        try:
            window.clipboard_clear()
            window.clipboard_append(DB_FILE)
            window.update()
            return True, "Database path copied to clipboard!"
        except Exception as e:
            return False, f"Could not copy to clipboard:\n{e}"
    
    @staticmethod
    def format_teacher_info(teacher):
        """Format teacher information for display"""
        return f"""
Teacher ID:   {teacher['id']}
Name:         {teacher['name']}
Department:   {teacher['department']}
Room Number:  {teacher['room_number']}
Location:     {teacher['location'] or 'N/A'}
        """
    
    @staticmethod
    def format_search_results(matches):
        """Format search results for display"""
        if not matches:
            return "No teachers found matching your search.\n"
        
        result = f"Found {len(matches)} match(es):\n\n"
        for i, teacher in enumerate(matches, 1):
            result += f"{'='*50}\n"
            result += f"Result {i}:\n"
            result += f"{'='*50}\n"
            result += f"Teacher ID:   {teacher['id']}\n"
            result += f"Name:         {teacher['name']}\n"
            result += f"Department:   {teacher['department']}\n"
            result += f"Room Number:  {teacher['room_number']}\n"
            result += f"Location:     {teacher['location']}\n\n"
        
        return result
