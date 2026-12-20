import os
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from ui.ui_main_window import Ui_MainWindow


class SmartHomeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # 1. 自動抓取首頁背景圖絕對路徑，確保所有組員電腦都能正常顯示
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "assets", "home_bg.jpg").replace("\\", "/")
        self.ui.page_home.setStyleSheet(f"""
            QWidget#page_home {{
                border-image: url({bg_path}) 0 0 0 0 stretch stretch;
            }}
        """)

        # 2. 預設停留在第 0 頁（首頁），點擊按鈕切換到第 1 頁（4 分頁主畫面）
        self.ui.stackedWidget.setCurrentIndex(0)
        self.ui.btn_enter_app.clicked.connect(
            lambda: self.ui.stackedWidget.setCurrentIndex(1)
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SmartHomeApp()
    window.show()
    sys.exit(app.exec())