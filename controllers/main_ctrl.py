from collections import defaultdict

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QTableWidgetItem,
    QMessageBox,
    QVBoxLayout
)

from services.db_manager import DatabaseManager

from services.history import (
    HistoryManager,
    AddRecordCommand,
    DeleteRecordCommand
)

from models.analyzer import EnergyAnalyzer
from models.scene import SceneManager

from models.billing import (
    TieredBilling,
    TimeOfUseBilling,
    compare_billing
)

from controllers.chart_widget import ChartWidget
from controllers.alert_observer import AlertObserver


# UI 警報觀察者
class UIAlertObserver:

    def __init__(self, ui):
        self.ui = ui

    def update(self, message):
        self.ui.lbl_alert_status.setText(
            f"⚠️ {message}"
        )
        QMessageBox.warning(
            None,
            "用電超標警報",
            f"⚠️ {message}\n系統已自動觸發模擬斷電保護！"
        )


class MainController:

    def __init__(self, ui):
        self.ui = ui

        # 初始化資料庫
        self.db = DatabaseManager()

        # 初始化分析模組
        self.analyzer = EnergyAnalyzer()

        # 初始化情境管理
        self.scene_manager = SceneManager()

        # 初始化操作紀錄
        self.history = HistoryManager()

        # 載入家電清單
        self.appliances = self.db.get_appliances()

        self.ui.combo_appliance.clear()

        for appliance in self.appliances:
            self.ui.combo_appliance.addItem(
                appliance["name"]
            )

        # 選擇家電時，自動帶入額定功率
        self.ui.combo_appliance.currentIndexChanged.connect(
            self.update_appliance_watt
        )

        self.update_appliance_watt()

        # 設定用電紀錄表格
        self.ui.table_records.setColumnCount(8)

        self.ui.table_records.setHorizontalHeaderLabels([
            "ID",
            "日期",
            "房間",
            "家電",
            "功率(W)",
            "使用時數",
            "待機狀態",
            "用電量(kWh)"
        ])

        # 連接用電紀錄按鈕
        self.ui.btn_add_record.clicked.connect(
            self.add_record
        )

        self.ui.btn_delete_record.clicked.connect(
            self.delete_record
        )

        self.ui.btn_undo_record.clicked.connect(
            self.undo_record
        )

        # 初始化電價選單
        self.ui.combo_tariff.clear()

        self.ui.combo_tariff.addItems([
            "累進電價",
            "時間電價"
        ])

        # 連接電費計算按鈕
        self.ui.btn_calc_bill.clicked.connect(
            self.calculate_bill
        )

        # 連接節能模擬
        self.ui.slider_ac_temp.valueChanged.connect(
            self.update_simulation
        )

        self.ui.chk_unplug_standby.stateChanged.connect(
            self.update_simulation
        )

        # 連接情境模式
        self.ui.btn_scene_home.clicked.connect(
            lambda: self.change_scene("home")
        )

        self.ui.btn_scene_away.clicked.connect(
            lambda: self.change_scene("away")
        )

        self.ui.btn_scene_sleep.clicked.connect(
            lambda: self.change_scene("sleep")
        )

        # 載入紀錄
        self.load_records()

        # 初始化圖表
        self.chart = ChartWidget()

        chart_layout = self.ui.widget_dashboard_chart.layout()

        if chart_layout is None:
            chart_layout = QVBoxLayout(
                self.ui.widget_dashboard_chart
            )

        chart_layout.addWidget(self.chart)

        # 初始化用電警報
        self.alert = AlertObserver(
            energy_limit=500,
            power_limit=700
        )

        self.alert_observer = UIAlertObserver(self.ui)

        self.alert.add_observer(
            self.alert_observer
        )

        self.alert_active = False

        # 初始化即時功率計時器
        self.timer = QTimer()
        self.timer.timeout.connect(
            self.update_live_power
        )

        self.timer.start(3000)

        # 更新畫面
        self.update_dashboard()
        self.update_charts()
        self.update_live_power()

    # 更新家電額定功率
    def update_appliance_watt(self):

        index = self.ui.combo_appliance.currentIndex()

        if index < 0:
            return

        appliance = self.appliances[index]

        self.ui.spin_watt.setValue(
            appliance["watt"]
        )

    # 載入用電紀錄
    def load_records(self):

        records = self.db.get_records()

        self.ui.table_records.setRowCount(
            len(records)
        )

        for row, record in enumerate(records):

            values = [
                record["id"],
                record["date"],
                record["room"],
                record["appliance"],
                record["watt"],
                record["hours"],
                "是" if record["is_standby"] else "否",
                record["kwh"]
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(
                    str(value)
                )

                self.ui.table_records.setItem(
                    row,
                    column,
                    item
                )

        self.ui.table_records.resizeColumnsToContents()

    # 新增用電紀錄
    def add_record(self):

        record = {
            "date": self.ui.date_record.date().toString(
                "yyyy-MM-dd"
            ),
            "room": self.ui.combo_room.currentText(),
            "appliance": self.ui.combo_appliance.currentText(),
            "watt": self.ui.spin_watt.value(),
            "hours": self.ui.spin_hours.value(),
            "is_standby": self.ui.chk_standby.isChecked()
        }

        if not record["room"] or not record["appliance"]:
            QMessageBox.warning(
                None,
                "資料錯誤",
                "請選擇房間及家電。"
            )
            return

        try:

            command = AddRecordCommand(
                self.db,
                record
            )

            self.history.execute(command)

            self.refresh_all()

            QMessageBox.information(
                None,
                "新增成功",
                "用電紀錄已新增！"
            )

        except Exception as e:

            QMessageBox.warning(
                None,
                "新增失敗",
                str(e)
            )

    # 刪除用電紀錄
    def delete_record(self):

        row = self.ui.table_records.currentRow()

        if row < 0:
            QMessageBox.warning(
                None,
                "提醒",
                "請先選擇要刪除的紀錄。"
            )
            return

        record_id = int(
            self.ui.table_records.item(
                row, 0
            ).text()
        )

        try:

            command = DeleteRecordCommand(
                self.db,
                record_id
            )

            result = self.history.execute(
                command
            )

            if result:

                self.refresh_all()

                QMessageBox.information(
                    None,
                    "刪除成功",
                    "用電紀錄已刪除！"
                )

            else:

                QMessageBox.warning(
                    None,
                    "刪除失敗",
                    "找不到這筆紀錄。"
                )

        except Exception as e:

            QMessageBox.warning(
                None,
                "刪除失敗",
                str(e)
            )

    # 復原上一個操作
    def undo_record(self):

        try:

            if self.history.undo():

                self.refresh_all()

                QMessageBox.information(
                    None,
                    "復原成功",
                    "已復原上一個操作！"
                )

            else:

                QMessageBox.information(
                    None,
                    "提醒",
                    "目前沒有可以復原的操作。"
                )

        except Exception as e:

            QMessageBox.warning(
                None,
                "復原失敗",
                str(e)
            )

    # 更新所有相關畫面
    def refresh_all(self):

        self.load_records()
        self.update_dashboard()
        self.update_charts()
        self.update_live_power()

    # 更新儀表板
    def update_dashboard(self):

        records = self.db.get_records()

        total_kwh = self.analyzer.total_kwh(
            records
        )

        total_cost = total_kwh * 3.0

        # 更新總用電量
        self.ui.lbl_total_kwh.setText(
            f"{total_kwh:.2f} kWh"
        )

        # 更新預估電費
        self.ui.lbl_total_cost.setText(
            f"${total_cost:.2f}"
        )

        # 動態更新累積用電進度條（以 500 度門檻為 100%）
        progress_val = min(int((total_kwh / 500.0) * 100), 100)
        self.ui.progress_tier.setValue(progress_val)

        # 更新家電用電排行
        ranking = self.analyzer.top_three(
            records
        )

        self.ui.table_ranking.setColumnCount(4)

        self.ui.table_ranking.setHorizontalHeaderLabels([
            "排名",
            "家電",
            "用電量(kWh)",
            "預估電費"
        ])

        self.ui.table_ranking.setRowCount(
            len(ranking)
        )

        for row, item in enumerate(ranking):

            values = [
                item["rank"],
                item["appliance"],
                item["kwh"],
                item["estimated_cost"]
            ]

            for column, value in enumerate(values):

                self.ui.table_ranking.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )

        self.ui.table_ranking.resizeColumnsToContents()

        # 更新節能模擬
        self.update_simulation()

    # 電費計算
    def calculate_bill(self):

        records = self.db.get_records()

        total_kwh = self.analyzer.total_kwh(
            records
        )

        if total_kwh <= 0:

            QMessageBox.information(
                None,
                "提醒",
                "目前沒有用電紀錄。"
            )
            return

        # 以目前選擇日期判斷夏月
        month = self.ui.date_record.date().month()

        is_summer = 6 <= month <= 9

        tariff = self.ui.combo_tariff.currentText()

        if tariff == "累進電價":

            cost = TieredBilling().calculate(
                total_kwh,
                is_summer
            )

        else:

            cost = TimeOfUseBilling().calculate(
                total_kwh,
                is_summer
            )
        comparison = compare_billing(

            total_kwh,

            is_summer

        )

        self.ui.lbl_bill_summary.setText(

            f"目前用電量：{total_kwh:.2f} 度\n"

            f"選擇方案：{tariff}\n"

            f"預估電費：${cost:.2f}\n"

            f"建議方案：{comparison['recommended']}\n"

            f"兩方案價差：${comparison['saving']:.2f}"

        )

    # 節能模擬
    def update_simulation(self):

        records = self.db.get_records()

        temp_increase = self.ui.slider_ac_temp.value()

        unplug_standby = (

            self.ui.chk_unplug_standby.isChecked()

        )

        result = self.analyzer.simulate_ac_saving(

            records,

            temp_increase=temp_increase,

            unplug_standby=unplug_standby

        )

        self.ui.lbl_ac_temp_val.setText(

            f"調高 {temp_increase} 度"

        )

        self.ui.lbl_sim_saved_money.setText(

            f"${result['saved_money']:.2f}"

        )

        self.ui.lbl_sim_saved_co2.setText(

            f"{result['saved_carbon']:.3f} kg"

        )

    # 情境模式切換
    def change_scene(self, scene):

        records = self.db.get_records()

        self.scene_manager.set_scene(scene)

        result = self.scene_manager.simulate(

            records

        )

        QMessageBox.information(

            None,

            "情境模式模擬",

            f"目前模式：{result['scene']}\n"

            f"原始用電量：{result['original_kwh']} 度\n"

            f"模擬用電量：{result['simulated_kwh']} 度\n"

            f"節省用電：{result['saved_kwh']} 度\n"

            f"預估節省電費：${result['saved_money']}"

        )

    # 更新用電圖表
    def update_charts(self):

        records = self.db.get_records()

        daily_usage = defaultdict(float)

        appliance_usage = defaultdict(float)

        for record in records:

            date = record["date"]

            appliance = record["appliance"]

            kwh = record["kwh"]

            daily_usage[date] += kwh

            appliance_usage[appliance] += kwh

        dates = sorted(

            daily_usage.keys()

        )

        daily_kwh = [

            round(daily_usage[date], 3)

            for date in dates

        ]

        # 排除零用電家電，避免圓餅圖出現無效比例
        positive_appliances = {

            name: value

            for name, value in appliance_usage.items()

            if value > 0

        }

        appliance_names = list(

            positive_appliances.keys()

        )

        appliance_kwh = list(

            positive_appliances.values()

        )

        self.chart.draw_charts(

            dates,

            daily_kwh,

            appliance_names,

            appliance_kwh

        )

    # 更新即時功率及用電警報
    def update_live_power(self):

        records = self.db.get_records()

        total_kwh = self.analyzer.total_kwh(

            records

        )

        # 以紀錄中的家電功率總和模擬即時功率
        current_watt = sum(

            record["watt"]

            for record in records

            if not record["is_standby"]

        )

        self.ui.lbl_live_watt.setText(

            f"{current_watt} W"

        )

        # 檢查是否超過警報門檻
        is_over_limit = (

            total_kwh >= self.alert.energy_limit

            or current_watt >= self.alert.power_limit

        )

        if is_over_limit and not self.alert_active:

            self.alert.check_usage(

                total_kwh,

                current_watt

            )

            self.alert_active = True

        elif not is_over_limit and self.alert_active:

            self.alert.restore_power()

            self.alert_active = False

            self.ui.lbl_alert_status.setText(

                "🟢 用電狀態正常"

            )