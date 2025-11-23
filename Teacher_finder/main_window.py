"""
Main Application Window Module
Contains the main UI and all teacher management views
"""
import tkinter as tk
from tkinter import messagebox
from config import COLORS, FONTS, WINDOW_SIZES, APP_NAME
from ui_components import UIComponents


class MainWindow:
    """Main application window"""
    
    def __init__(self, db_manager, is_admin, username, on_admin_login, on_logout):
        """
        Initialize main window
        
        Args:
            db_manager: DatabaseManager instance
            is_admin: Boolean indicating admin mode
            username: Current user's username (None for public mode)
            on_admin_login: Callback function when admin login button is clicked
            on_logout: Callback function when user logs out
        """
        self.db_manager = db_manager
        self.is_admin = is_admin
        self.username = username
        self.on_admin_login = on_admin_login
        self.on_logout = on_logout
        
        self.window = tk.Tk()
        mode_text = "Admin Panel" if is_admin else "Public Access"
        self.window.title(f"{APP_NAME} - {mode_text}")
        self.window.geometry(WINDOW_SIZES['main'])
        self.window.configure(bg=COLORS['light'])
        
        UIComponents.center_window(self.window)
        self._create_widgets()
    
    def _create_widgets(self):
        """Create main window widgets"""
        # Top Bar
        self._create_top_bar()
        
        # Main Container
        main_container = tk.Frame(self.window, bg=COLORS['light'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left Panel - Menu
        self._create_left_panel(main_container)
        
        # Right Panel - Content Area
        self.right_panel = tk.Frame(main_container, bg='white', relief='solid', borderwidth=1)
        self.right_panel.pack(side='right', fill='both', expand=True)
        
        # Show search by default
        self.show_search()
    
    def _create_top_bar(self):
        """Create top navigation bar"""
        top_frame = tk.Frame(self.window, bg=COLORS['primary'], height=60)
        top_frame.pack(fill='x')
        top_frame.pack_propagate(False)
        
        mode_text = "Admin Panel" if self.is_admin else "Public Access"
        UIComponents.create_label(
            top_frame,
            text=f"{APP_NAME} - {mode_text}",
            font_key='title',
            color_key='white',
            bg=COLORS['primary']
        ).pack(side='left', padx=20, pady=15)
        
        # Conditional button: Admin Login (public mode) or Logout (admin mode)
        if self.is_admin:
            UIComponents.create_button(
                top_frame,
                text="Logout",
                command=self._logout,
                color_key='danger',
                font_key='button'
            ).pack(side='right', padx=20)
        else:
            UIComponents.create_button(
                top_frame,
                text="Edit Teacher",
                command=self._admin_login,
                color_key='success',
                font_key='button'
            ).pack(side='right', padx=20)
    
    def _create_left_panel(self, parent):
        """Create left menu panel"""
        left_panel = tk.Frame(parent, bg=COLORS['secondary'], width=200)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        left_panel.pack_propagate(False)
        
        UIComponents.create_label(
            left_panel,
            text="Menu",
            font_key='subtitle',
            color_key='white',
            bg=COLORS['secondary']
        ).pack(pady=15)
        
        # Menu Buttons
        buttons_config = [
            ("Search Teacher", self.show_search, True),
            ("View All Teachers", self.show_all_teachers, True),
        ]
        
        # Add admin-only buttons if in admin mode
        if self.is_admin:
            buttons_config.extend([
                ("Database Info", self.show_database_info, True),
                ("Add Teacher", self.show_add_teacher, True),
                ("Edit Teacher", self.show_edit_teacher, True),
                ("Delete Teacher", self.show_delete_teacher, True),
            ])
        
        for text, command, enabled in buttons_config:
            if enabled:
                UIComponents.create_button(
                    left_panel,
                    text=text,
                    command=command,
                    color_key='info',
                    width=18,
                    height=2
                ).pack(pady=5, padx=10)
    
    def _clear_right_panel(self):
        """Clear all widgets from right panel"""
        for widget in self.right_panel.winfo_children():
            widget.destroy()
    
    # ============== VIEW: SEARCH ==============
    
    def show_search(self):
        """Show search interface"""
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="Search Teacher",
            font_key='title'
        ).pack(pady=20)
        
        # Search Frame
        search_frame = tk.Frame(self.right_panel, bg='white')
        search_frame.pack(pady=10)
        
        UIComponents.create_label(
            search_frame,
            text="Enter Name or ID:",
            font_key='normal'
        ).pack(side='left', padx=5)
        
        self.search_entry = UIComponents.create_entry(search_frame, width=30)
        self.search_entry.pack(side='left', padx=5)
        
        UIComponents.create_button(
            search_frame,
            text="Search",
            command=self._perform_search,
            color_key='info'
        ).pack(side='left', padx=5)
        
        # Results Area
        results_frame = tk.Frame(self.right_panel, bg='white')
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        UIComponents.create_label(
            results_frame,
            text="Search Results:",
            font_key='heading'
        ).pack(anchor='w', pady=5)
        
        self.results_text = UIComponents.create_scrolled_text(results_frame, height=15)
        self.results_text.pack(fill='both', expand=True)
        
        # Bind Enter key
        self.search_entry.bind('<Return>', lambda e: self._perform_search())
        self.search_entry.focus()
    
    def _perform_search(self):
        """Perform search and display results"""
        query = self.search_entry.get().strip()
        
        if not query:
            messagebox.showwarning("Warning", "Please enter a search term!")
            return
        
        self.results_text.delete(1.0, tk.END)
        matches = self.db_manager.search_teacher(query)
        result_text = UIComponents.format_search_results(matches)
        self.results_text.insert(tk.END, result_text)
    
    # ============== VIEW: ALL TEACHERS ==============
    
    def show_all_teachers(self):
        """Show all teachers in a table"""
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="All Teachers",
            font_key='title'
        ).pack(pady=20)
        
        # Create Treeview
        tree_frame, self.tree = UIComponents.create_treeview(
            self.right_panel,
            columns=("ID", "Name", "Department", "Room", "Location"),
            headings=("Teacher ID", "Name", "Department", "Room Number", "Location"),
            column_widths=(80, 150, 100, 100, 250)
        )
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Insert data
        teachers = self.db_manager.get_all_teachers()
        for teacher in teachers:
            self.tree.insert("", "end", values=(
                teacher['id'],
                teacher['name'],
                teacher['department'],
                teacher['room_number'],
                teacher['location']
            ))
        
        # Total count
        UIComponents.create_label(
            self.right_panel,
            text=f"Total Teachers: {len(teachers)}",
            font_key='normal_bold'
        ).pack(pady=10)
    
    # ============== VIEW: DATABASE INFO ==============
    
    def show_database_info(self):
        """Show database information"""
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="Database Information",
            font_key='title'
        ).pack(pady=20)
        
        # Info Frame
        info_frame = tk.Frame(self.right_panel, bg='white')
        info_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Get and display database info
        info_text = UIComponents.show_database_info_text(self.db_manager)
        
        info_display = UIComponents.create_scrolled_text(
            info_frame,
            height=20,
            bg=COLORS['bg_light'],
            fg=COLORS['text_dark']
        )
        info_display.pack(fill='both', expand=True, padx=10, pady=10)
        info_display.insert(1.0, info_text)
        info_display.config(state='disabled')
        
        # Button frame
        button_frame = tk.Frame(self.right_panel, bg='white')
        button_frame.pack(pady=10)
        
        UIComponents.create_button(
            button_frame,
            text="Open Database Folder",
            command=self._open_database_folder,
            color_key='info'
        ).pack(side='left', padx=5)
        
        UIComponents.create_button(
            button_frame,
            text="Copy Path to Clipboard",
            command=self._copy_path_to_clipboard,
            color_key='success'
        ).pack(side='left', padx=5)
    
    def _open_database_folder(self):
        """Open database folder"""
        success, message = UIComponents.open_database_folder()
        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)
    
    def _copy_path_to_clipboard(self):
        """Copy database path to clipboard"""
        success, message = UIComponents.copy_path_to_clipboard(self.window)
        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)
    
    # ============== VIEW: ADD TEACHER ==============
    
    def show_add_teacher(self):
        """Show add teacher form"""
        if not self.is_admin:
            self._show_admin_required("Add Teacher")
            return
        
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="Add New Teacher",
            font_key='title'
        ).pack(pady=20)
        
        # Form Frame
        form_frame = tk.Frame(self.right_panel, bg='white')
        form_frame.pack(pady=20)
        
        # Teacher ID (auto-generated)
        new_id = self.db_manager.generate_teacher_id()
        UIComponents.create_label(form_frame, text="Teacher ID:").grid(row=0, column=0, sticky='w', pady=10, padx=10)
        UIComponents.create_label(
            form_frame,
            text=new_id,
            font_key='normal_bold',
            color_key='success'
        ).grid(row=0, column=1, sticky='w', pady=10)
        
        # Name
        UIComponents.create_label(form_frame, text="Name:").grid(row=1, column=0, sticky='w', pady=10, padx=10)
        name_entry = UIComponents.create_entry(form_frame, width=30)
        name_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Department
        UIComponents.create_label(form_frame, text="Department:").grid(row=2, column=0, sticky='w', pady=10, padx=10)
        dept_entry = UIComponents.create_entry(form_frame, width=30)
        dept_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Room Number
        UIComponents.create_label(form_frame, text="Room Number:").grid(row=3, column=0, sticky='w', pady=10, padx=10)
        room_entry = UIComponents.create_entry(form_frame, width=30)
        room_entry.grid(row=3, column=1, pady=10, padx=10)
        
        # Location
        UIComponents.create_label(form_frame, text="Location:").grid(row=4, column=0, sticky='w', pady=10, padx=10)
        location_entry = UIComponents.create_entry(form_frame, width=30)
        location_entry.grid(row=4, column=1, pady=10, padx=10)
        
        # Add Button
        def add_teacher_action():
            name = name_entry.get().strip()
            dept = dept_entry.get().strip()
            room = room_entry.get().strip()
            location = location_entry.get().strip()
            
            if not name or not dept or not room:
                messagebox.showerror("Error", "Name, Department, and Room Number are required!")
                return
            
            # Check duplicate
            if self.db_manager.check_duplicate_teacher(name, dept):
                if not messagebox.askyesno("Duplicate Found", 
                    f"Teacher '{name}' from '{dept}' already exists.\nDo you still want to add?"):
                    return
            
            if self.db_manager.add_teacher(new_id, name, dept, room, location):
                messagebox.showinfo("Success", f"Teacher '{name}' added successfully with ID: {new_id}")
                self.show_all_teachers()
            else:
                messagebox.showerror("Error", "Failed to add teacher to database!")
        
        UIComponents.create_button(
            form_frame,
            text="Add Teacher",
            command=add_teacher_action,
            color_key='success',
            font_key='button_large',
            width=20
        ).grid(row=5, column=0, columnspan=2, pady=20)
    
    # ============== VIEW: EDIT TEACHER ==============
    
    def show_edit_teacher(self):
        """Show edit teacher interface"""
        if not self.is_admin:
            self._show_admin_required("Edit Teacher")
            return
        
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="Edit Teacher",
            font_key='title'
        ).pack(pady=20)
        
        # Search Frame
        search_frame = tk.Frame(self.right_panel, bg='white')
        search_frame.pack(pady=10)
        
        UIComponents.create_label(
            search_frame,
            text="Enter Teacher ID:"
        ).pack(side='left', padx=5)
        
        id_entry = UIComponents.create_entry(search_frame, width=15)
        id_entry.pack(side='left', padx=5)
        
        # Form Frame (initially hidden)
        form_frame = tk.Frame(self.right_panel, bg='white')
        
        def load_teacher():
            tid = id_entry.get().strip().upper()
            
            teacher = self.db_manager.get_teacher_by_id(tid)
            if not teacher:
                messagebox.showerror("Error", f"Teacher with ID '{tid}' not found!")
                return
            
            # Clear form
            for widget in form_frame.winfo_children():
                widget.destroy()
            
            form_frame.pack(pady=20)
            
            # Show form with current data
            UIComponents.create_label(form_frame, text="Teacher ID:").grid(row=0, column=0, sticky='w', pady=10, padx=10)
            UIComponents.create_label(
                form_frame,
                text=tid,
                font_key='normal_bold',
                color_key='info'
            ).grid(row=0, column=1, sticky='w', pady=10)
            
            UIComponents.create_label(form_frame, text="Name:").grid(row=1, column=0, sticky='w', pady=10, padx=10)
            name_entry = UIComponents.create_entry(form_frame, width=30)
            name_entry.insert(0, teacher['name'])
            name_entry.grid(row=1, column=1, pady=10, padx=10)
            
            UIComponents.create_label(form_frame, text="Department:").grid(row=2, column=0, sticky='w', pady=10, padx=10)
            dept_entry = UIComponents.create_entry(form_frame, width=30)
            dept_entry.insert(0, teacher['department'])
            dept_entry.grid(row=2, column=1, pady=10, padx=10)
            
            UIComponents.create_label(form_frame, text="Room Number:").grid(row=3, column=0, sticky='w', pady=10, padx=10)
            room_entry = UIComponents.create_entry(form_frame, width=30)
            room_entry.insert(0, teacher['room_number'])
            room_entry.grid(row=3, column=1, pady=10, padx=10)
            
            UIComponents.create_label(form_frame, text="Location:").grid(row=4, column=0, sticky='w', pady=10, padx=10)
            location_entry = UIComponents.create_entry(form_frame, width=30)
            location_entry.insert(0, teacher['location'] or '')
            location_entry.grid(row=4, column=1, pady=10, padx=10)
            
            def update_teacher_action():
                name = name_entry.get().strip()
                dept = dept_entry.get().strip()
                room = room_entry.get().strip()
                location = location_entry.get().strip()
                
                if not name or not dept or not room:
                    messagebox.showerror("Error", "Name, Department, and Room Number are required!")
                    return
                
                if self.db_manager.update_teacher(tid, name, dept, room, location):
                    messagebox.showinfo("Success", f"Teacher '{tid}' updated successfully!")
                    self.show_all_teachers()
                else:
                    messagebox.showerror("Error", "Failed to update teacher!")
            
            UIComponents.create_button(
                form_frame,
                text="Update Teacher",
                command=update_teacher_action,
                color_key='warning',
                font_key='button_large',
                width=20
            ).grid(row=5, column=0, columnspan=2, pady=20)
        
        UIComponents.create_button(
            search_frame,
            text="Load",
            command=load_teacher,
            color_key='info'
        ).pack(side='left', padx=5)
        
        id_entry.bind('<Return>', lambda e: load_teacher())
    
    # ============== VIEW: DELETE TEACHER ==============
    
    def show_delete_teacher(self):
        """Show delete teacher interface"""
        if not self.is_admin:
            self._show_admin_required("Delete Teacher")
            return
        
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text="Delete Teacher",
            font_key='title',
            color_key='danger'
        ).pack(pady=20)
        
        # Search Frame
        search_frame = tk.Frame(self.right_panel, bg='white')
        search_frame.pack(pady=10)
        
        UIComponents.create_label(
            search_frame,
            text="Enter Teacher ID:"
        ).pack(side='left', padx=5)
        
        id_entry = UIComponents.create_entry(search_frame, width=15)
        id_entry.pack(side='left', padx=5)
        
        # Info Frame
        info_frame = tk.Frame(self.right_panel, bg='white')
        
        def load_teacher():
            tid = id_entry.get().strip().upper()
            
            teacher = self.db_manager.get_teacher_by_id(tid)
            if not teacher:
                messagebox.showerror("Error", f"Teacher with ID '{tid}' not found!")
                return
            
            # Clear info frame
            for widget in info_frame.winfo_children():
                widget.destroy()
            
            info_frame.pack(pady=20)
            
            # Show teacher info
            UIComponents.create_label(
                info_frame,
                text="Teacher Information:",
                font_key='heading'
            ).pack(anchor='w', pady=10)
            
            info_text = UIComponents.format_teacher_info(teacher)
            
            tk.Label(
                info_frame,
                text=info_text,
                font=FONTS['monospace'],
                bg=COLORS['warning_bg'],
                fg=COLORS['warning_text'],
                justify='left',
                padx=20,
                pady=10
            ).pack(pady=10)
            
            def delete_teacher_action():
                if messagebox.askyesno("Confirm Delete", 
                    f"Are you sure you want to delete teacher '{tid}'?\n\nThis action cannot be undone!"):
                    if self.db_manager.delete_teacher(tid):
                        messagebox.showinfo("Success", f"Teacher '{tid}' deleted successfully!")
                        self.show_all_teachers()
                    else:
                        messagebox.showerror("Error", "Failed to delete teacher!")
            
            UIComponents.create_button(
                info_frame,
                text="⚠ DELETE TEACHER ⚠",
                command=delete_teacher_action,
                color_key='danger',
                font_key='button_large',
                width=25
            ).pack(pady=20)
        
        UIComponents.create_button(
            search_frame,
            text="Load",
            command=load_teacher,
            color_key='info'
        ).pack(side='left', padx=5)
        
        id_entry.bind('<Return>', lambda e: load_teacher())
    
    # ============== ADMIN LOGIN & LOGOUT ==============
    
    def _admin_login(self):
        """Show admin login window"""
        self.on_admin_login()
    
    def _show_admin_required(self, feature_name):
        """Show admin login required message"""
        self._clear_right_panel()
        
        UIComponents.create_label(
            self.right_panel,
            text=f"🔒 {feature_name}",
            font_key='title',
            color_key='warning'
        ).pack(pady=30)
        
        UIComponents.create_label(
            self.right_panel,
            text="Administrator Access Required",
            font_key='heading'
        ).pack(pady=10)
        
        UIComponents.create_label(
            self.right_panel,
            text="This feature is only available to administrators.\nPlease log in with admin credentials to continue.",
            font_key='normal'
        ).pack(pady=20)
        
        UIComponents.create_button(
            self.right_panel,
            text="Admin Login",
            command=self._admin_login,
            color_key='success',
            font_key='button_large',
            width=20
        ).pack(pady=20)
    
    def _logout(self):
        """Logout and return to public mode"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout and return to public mode?"):
            self.window.destroy()
            self.on_logout()
    
    def run(self):
        """Run the main window"""
        self.window.mainloop()
