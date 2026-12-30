from PyQt6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False

class ChartWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        # 建立圖表畫布
        self.figure = Figure(figsize=(8, 5))
        self.canvas = FigureCanvasQTAgg(self.figure)

        # 建立版面配置
        self.layout = QVBoxLayout()
        self.layout.addWidget(self.canvas)
        self.setLayout(self.layout)

    def draw_daily_trend(self, dates, kwh_values):
        # 清除舊圖表
        self.figure.clear()

        # 建立折線圖
        ax = self.figure.add_subplot(111)
        ax.plot(dates, kwh_values, marker="o")

        # 設定圖表標題與座標軸
        ax.set_title("Daily Electricity Usage")
        ax.set_xlabel("Date")
        ax.set_ylabel("Electricity (kWh)")

        # 調整排版並顯示
        self.figure.tight_layout()
        self.canvas.draw()

    def draw_appliance_pie(self, appliance_names, kwh_values):
        # 清除舊圖表
        self.figure.clear()

        # 建立圓餅圖
        ax = self.figure.add_subplot(111)
        ax.pie(
            kwh_values,
            labels=appliance_names,
            autopct="%1.1f%%",
            startangle=90
        )

        # 設定標題
        ax.set_title("Appliance Electricity Usage")

        # 調整排版並顯示
        self.figure.tight_layout()
        self.canvas.draw()

if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = ChartWidget()
    window.draw_appliance_pie(
        ["冷氣", "冰箱", "電視", "電腦"],
        [50, 25, 15, 10]
    )

    window.setWindowTitle("智慧家庭用電管理 - 圖表測試")
    window.resize(800, 500)
    window.show()

    sys.exit(app.exec())