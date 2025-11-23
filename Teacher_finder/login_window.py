"""
Login Window Module
Handles user authentication and mode selection
"""
import tkinter as tk
from tkinter import messagebox
from config import COLORS, FONTS, WINDOW_SIZES, APP_NAME
from ui_components import UIComponents


class LoginWindow:
    """Modal login dialog for admin authentication"""
    
    def __init__(self, parent, db_manager, on_login_success):
        """
        Initialize login window as modal dialog
        
        Args:
            parent: Parent window (main window)
            db_manager: DatabaseManager instance
            on_login_success: Callback function(is_admin, username) when login succeeds
        """
        self.db_manager = db_manager
        self.on_login_success = on_login_success
        self.parent = parent
        
        # Create as Toplevel (modal dialog) instead of Tk (separate window)
        self.window = tk.Toplevel(parent)
        self.window.title(f"{APP_NAME} - Admin Login")
        self.window.geometry(WINDOW_SIZES['login'])
        self.window.resizable(False, False)
        self.window.configure(bg=COLORS['primary'])
        
        # Make it modal
        self.window.transient(parent)
        self.window.grab_set()
        
        UIComponents.center_window(self.window)
        self._create_widgets()
        
        # Focus on this window
        self.window.focus_force()
    
    def _create_widgets(self):
        """Create login window widgets"""
        # Title
        UIComponents.create_label(
            self.window,
            text=APP_NAME,
            font_key='title',
            color_key='white',
            bg=COLORS['primary']
        ).pack(pady=15)
        
        # Subtitle
        UIComponents.create_label(
            self.window,
            text="Administrator Login",
            font_key='heading',
            color_key='white',
            bg=COLORS['primary']
        ).pack(pady=(0, 5))
        
        # Description
        UIComponents.create_label(
            self.window,
            text="Administrator access required for managing teacher data",
            font_key='normal',
            color_key='white',
            bg=COLORS['primary']
        ).pack(pady=(0, 15))
        
        # Login Frame
        login_frame = tk.Frame(self.window, bg=COLORS['secondary'], padx=30, pady=25)
        login_frame.pack(pady=15, padx=40, fill='both', expand=True)
        
        # Username
        UIComponents.create_label(
            login_frame,
            text="Username:",
            font_key='normal',
            color_key='white',
            bg=COLORS['secondary']
        ).grid(row=0, column=0, sticky='w', pady=8, padx=5)
        
        self.username_entry = UIComponents.create_entry(login_frame, width=28)
        self.username_entry.grid(row=0, column=1, pady=8, padx=5)
        
        # Password
        UIComponents.create_label(
            login_frame,
            text="Password:",
            font_key='normal',
            color_key='white',
            bg=COLORS['secondary']
        ).grid(row=1, column=0, sticky='w', pady=8, padx=5)
        
        self.password_entry = UIComponents.create_entry(login_frame, width=28, show='*')
        self.password_entry.grid(row=1, column=1, pady=8, padx=5)
        
        # Login Button
        UIComponents.create_button(
            login_frame,
            text="Login",
            command=self._login,
            color_key='success',
            font_key='normal_bold',
            width=22
        ).grid(row=2, column=0, columnspan=2, pady=20)
        
        # Focus on username
        self.username_entry.focus()
        
        # Bind Enter key
        self.window.bind('<Return>', lambda e: self._login())
    
    def _login(self):
        """Handle admin login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return
        
        if self.db_manager.verify_admin(username, password):
            self.window.destroy()
            self.on_login_success(is_admin=True, username=username)
        else:
            messagebox.showerror("Error", "Invalid admin credentials!")
