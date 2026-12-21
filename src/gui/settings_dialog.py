"""Display settings for Askit."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QVBoxLayout

class SettingsDialog(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle('Display settings')
        self.setMinimumWidth(360)
        self.setStyleSheet('QDialog { background: #252525; color: #eeeeee; } QLabel { color: #eeeeee; } QComboBox { background: #383838; color: white; padding: 6px; } QPushButton { padding: 6px 16px; }')
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.fps_combo = QComboBox()
        for fps in (30, 60, 120, 144, 165):
            self.fps_combo.addItem(f'{fps} FPS', fps)
        index = self.fps_combo.findData(config.rendering.target_fps)
        self.fps_combo.setCurrentIndex(max(index, 0))
        form.addRow('Frame rate', self.fps_combo)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel, Qt.Horizontal)
        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save(self):
        self.config.rendering.target_fps = self.fps_combo.currentData()
        self.config.save()
        self.accept()
