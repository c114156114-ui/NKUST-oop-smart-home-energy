
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False


class ChartWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.figure = Figure(figsize=(10, 4))
        self.canvas = FigureCanvasQTAgg(self.figure)

        self.layout = QVBoxLayout()
        self.layout.addWidget(self.canvas)
        self.setLayout(self.layout)

    def draw_charts(
        self,
        dates,
        daily_kwh,
        appliance_names,
        appliance_kwh
    ):
        self.figure.clear()

        # 左側：每日用電趨勢
        ax1 = self.figure.add_subplot(121)

        if dates and daily_kwh:
            ax1.plot(
                dates,
                daily_kwh,
                marker="o"
            )

        ax1.set_title("Daily Electricity Usage")
        ax1.set_xlabel("Date")
        ax1.set_ylabel("Electricity (kWh)")
        ax1.tick_params(axis="x", rotation=45)

        # 右側：家電用電比例
        ax2 = self.figure.add_subplot(122)

        if appliance_names and appliance_kwh:
            ax2.pie(
                appliance_kwh,
                labels=appliance_names,
                autopct="%1.1f%%",
                startangle=90
            )
            ax2.set_title("Appliance Electricity Usage")
        else:
            ax2.set_title("No Appliance Data")

        self.figure.tight_layout()
        self.canvas.draw()