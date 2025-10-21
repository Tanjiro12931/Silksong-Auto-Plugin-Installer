import sys
import os
import zipfile
import json
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QFileDialog, QMessageBox, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize, QPropertyAnimation, QRect
from PyQt6.QtGui import QFont
import qtawesome as qa

# --- CONFIGURATION FILE SETUP ---
CONFIG_FILE = "bepinex_config.json"
DEFAULT_CONFIG = {"plugins_dir": None}

class PluginInstallerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Silksong Plugin Installer BY TAN")
        self.setGeometry(100, 100, 700, 450)
        self.plugins_dir = self.load_plugins_dir()
        self.apply_styles()
        self.init_ui()

    # --- Persistence Handlers ---
    def load_plugins_dir(self):
        """Load the saved plugins directory from a JSON file."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                    return config.get("plugins_dir")
            except Exception as e:
                print(f"Error loading config: {e}")
        return None

    def save_plugins_dir(self, directory):
        """Save the plugins directory to a JSON file."""
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump({"plugins_dir": directory}, f, indent=4)
            self.plugins_dir = directory
        except Exception as e:
            print(f"Error saving config: {e}")

    # --- UI Setup and Styling ---
    def apply_styles(self):
        """Applies advanced CSS styles with gradients and animations."""
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1E3A8A, stop:1 #111827); /* Dark Blue Gradient */
                color: #E5E7EB; /* Light Gray Text */
                font-size: 14px;
                border-radius: 12px;
            }
            QLabel#title {
                font-size: 28px;
                font-weight: bold;
                color: #A5B4FC; /* Brighter Indigo */
            }
            QLabel#status {
                font-size: 16px;
                color: #9CA3AF;
            }
            /* Custom Button Styling with Hover/Press Effects */
            QPushButton {
                background-color: #4F46E5; /* Indigo Base */
                border: none;
                padding: 15px 30px;
                border-radius: 8px;
                font-weight: bold;
                color: white;
                box-shadow: 0 4px #3730A3; /* Shadow for 3D effect */
                transition: all 0.1s; /* Important for animation */
            }
            QPushButton:hover {
                background-color: #6366F1; /* Lighter on hover */
                box-shadow: 0 6px #3730A3; /* Lift effect */
            }
            QPushButton:pressed {
                background-color: #4338CA; /* Darker on press */
                box-shadow: 0 2px #3730A3; /* Depress effect */
                transform: translateY(2px); /* Move down slightly */
            }
        """)

    def init_ui(self):
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)
        
        # Title
        title_label = QLabel("Silksong Plugin Installer BY TAN")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)
        
        main_layout.addSpacing(10)

        # 1. Directory Selection Section
        dir_layout = QVBoxLayout()
        
        dir_header = QLabel("1. Select Your BepInEx Plugins Directory")
        dir_header.setObjectName("status")
        dir_layout.addWidget(dir_header)
        
        self.dir_status_label = QLabel("Path Not Set")
        self.dir_status_label.setWordWrap(True)
        self.dir_status_label.setObjectName("dir_path")
        self.dir_status_label.setStyleSheet("color: #D1D5DB; padding: 5px; border: 1px dashed #4B5563; border-radius: 4px;")
        dir_layout.addWidget(self.dir_status_label)

        # FIX: Changed 'fa' to 'fa5s' (Font Awesome 5 Solid) to resolve the Invalid font prefix error
        self.dir_button = QPushButton(qa.icon("fa5s.folder-open", color="#FFFFFF"), "Select Plugins Folder")
        self.dir_button.setIconSize(QSize(20, 20))
        self.dir_button.clicked.connect(self.select_plugins_dir)
        dir_layout.addWidget(self.dir_button)
        
        main_layout.addLayout(dir_layout)
        main_layout.addSpacing(20)

        # 2. ZIP Extraction Section
        zip_layout = QVBoxLayout()
        
        zip_header = QLabel("2. Put Your Plugins ZIP File Here")
        zip_header.setObjectName("status")
        zip_layout.addWidget(zip_header)
        
        # FIX: Changed 'fa' to 'fa5s' and updated icon name
        self.zip_button = QPushButton(qa.icon("fa5s.file-archive", color="#FFFFFF"), "Select and Install ZIP")
        self.zip_button.setIconSize(QSize(20, 20))
        self.zip_button.clicked.connect(self.select_and_extract_zip)
        
        # Initial state check
        if not self.plugins_dir:
            self.zip_button.setEnabled(False)
            self.zip_button.setStyleSheet(self.styleSheet() + "QPushButton {opacity: 0.5;}") # Simple way to dim
        
        zip_layout.addWidget(self.zip_button)
        main_layout.addLayout(zip_layout)
        
        # Spacer to push content up
        main_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        # Initialize status based on loaded config
        self.update_dir_status()
        
    def update_dir_status(self):
        """Updates the directory status label and zip button state."""
        if self.plugins_dir and os.path.isdir(self.plugins_dir):
            self.dir_status_label.setText(f"✓ Plugins Path Saved:\n{self.plugins_dir}")
            self.dir_status_label.setStyleSheet("color: #4ADE80; padding: 5px; border: 1px solid #4ADE80; border-radius: 4px;")
            self.zip_button.setEnabled(True)
            self.zip_button.setStyleSheet(self.styleSheet()) # Reset button style
        else:
            self.dir_status_label.setText("Plugins directory is not yet selected or is invalid.")
            self.dir_status_label.setStyleSheet("color: #F87171; padding: 5px; border: 1px dashed #EF4444; border-radius: 4px;")
            self.zip_button.setEnabled(False)
            self.zip_button.setStyleSheet(self.styleSheet() + "QPushButton {opacity: 0.5; background-color: #6B7280; box-shadow: none;}")
            self.plugins_dir = None # Clear invalid path

    # --- Core Logic ---
    def select_plugins_dir(self):
        """Opens a file dialog for the user to select the BepInEx plugins directory."""
        directory = QFileDialog.getExistingDirectory(self, "Select BepInEx Plugins Directory")
        if directory:
            self.save_plugins_dir(directory)
            self.update_dir_status()
            QMessageBox.information(self, "Success", f"Plugins directory saved:\n{directory}")

    def select_and_extract_zip(self):
        """Opens a file dialog for a ZIP file and extracts it to the saved directory."""
        if not self.plugins_dir or not os.path.isdir(self.plugins_dir):
            QMessageBox.warning(self, "Path Missing", "Please select and save your BepInEx plugins directory first.")
            return

        zip_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Plugins ZIP File", 
            "", 
            "ZIP Files (*.zip)"
        )

        if zip_path:
            self.extract_zip_file(zip_path)

    def extract_zip_file(self, zip_path):
        """Performs the actual extraction using the zipfile module."""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Extract all contents to the saved plugins directory
                zip_ref.extractall(self.plugins_dir)
            
            QMessageBox.information(
                self, 
                "Extraction Complete!", 
                f"Successfully extracted all contents from '{os.path.basename(zip_path)}' to:\n{self.plugins_dir}"
            )
        except zipfile.BadZipFile:
            QMessageBox.critical(self, "Error", "The selected file is not a valid ZIP file.")
        except Exception as e:
            QMessageBox.critical(self, "Extraction Error", f"An unexpected error occurred during extraction:\n{e}")

# --- Application Execution ---
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # This section remains clean as the environment automatically handles DPI scaling
    
    installer = PluginInstallerApp()
    installer.show()
    
    sys.exit(app.exec())
