
import os
import sys

from PyQt6.QtWidgets import QApplication, QMainWindow

from ui.ui_main_window import Ui_MainWindow
from controllers.main_ctrl import MainController


class SmartHomeApp(QMainWindow):

    def __init__(self):
        super().__init__()

        # 初始化 UI
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # 初始化主控制器
        self.controller = MainController(self.ui)

        # 設定首頁背景
        base_dir = os.path.dirname(
            os.path.abspath(__file__)
        )

        bg_path = os.path.join(
            base_dir,
            "assets",
            "home_bg.jpg"
        ).replace("\\", "/")

        self.ui.page_home.setStyleSheet(f"""
            QWidget#page_home {{
                border-image: url({bg_path}) 0 0 0 0 stretch stretch;
            }}
        """)

        # 預設顯示首頁
        self.ui.stackedWidget.setCurrentIndex(0)

        # 進入系統
        self.ui.btn_enter_app.clicked.connect(
            lambda: self.ui.stackedWidget.setCurrentIndex(1)
        )


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SmartHomeApp()
    window.show()

    sys.exit(app.exec())