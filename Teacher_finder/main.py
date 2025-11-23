"""
Teacher Information System - Main Entry Point
A well-organized, modular application for managing teacher information

Author: Optimized Version
Version: 2.0
"""

from database_manager import DatabaseManager
from login_window import LoginWindow
from main_window import MainWindow


class TeacherFinderApp:
    """Main application controller"""
    
    def __init__(self):
        """Initialize the application"""
        self.db_manager = DatabaseManager()
        self.current_window = None
        self.start_public_mode()
    
    def start_public_mode(self):
        """Start the application in public mode (no login required)"""
        self.current_window = MainWindow(
            self.db_manager,
            is_admin=False,
            username=None,
            on_admin_login=self.show_admin_login,
            on_logout=self.return_to_public_mode
        )
        self.current_window.run()
    
    def show_admin_login(self):
        """Show admin login window as modal dialog"""
        try:
            if self.current_window and hasattr(self.current_window, 'window'):
                parent_window = self.current_window.window
                LoginWindow(parent_window, self.db_manager, self.on_admin_login_success)
        except Exception as e:
            print(f"[ERROR] Opening admin login: {e}")
    
    def on_admin_login_success(self, is_admin, username):
        """
        Callback when admin login is successful
        
        Args:
            is_admin: Boolean indicating admin mode (should always be True)
            username: Username of logged in admin
        """
        if self.current_window:
            self.current_window.window.destroy()
        
        self.current_window = MainWindow(
            self.db_manager,
            is_admin=is_admin,
            username=username,
            on_admin_login=self.show_admin_login,
            on_logout=self.return_to_public_mode
        )
        self.current_window.run()
    
    def return_to_public_mode(self):
        """Return to public mode after logout"""
        if self.current_window:
            self.current_window.window.destroy()
        
        self.start_public_mode()


def main():
    """Main entry point"""
    print("=" * 60)
    print("Teacher Information System v2.0")
    print("=" * 60)
    print("Starting application...")
    
    app = TeacherFinderApp()


if __name__ == "__main__":
    main()
