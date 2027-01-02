from datetime import datetime


class AlertObserver:

    def __init__(self, energy_limit=500, power_limit=700):
        # 設定用電警報門檻
        self.energy_limit = energy_limit
        self.power_limit = power_limit

        # 記錄警報狀態
        self.alert_logs = []
        self.observers = []
        self.is_power_off = False

    def add_observer(self, observer):
        # 新增觀察者
        self.observers.append(observer)

    def notify_observers(self, message):
        # 通知所有觀察者
        for observer in self.observers:
            observer.update(message)

    def check_usage(self, total_kwh, current_watt):
        # 檢查累積用電量
        if total_kwh >= self.energy_limit:
            self.trigger_alert(
                f"累積用電量過高：{total_kwh} 度"
            )

        # 檢查即時功率
        if current_watt >= self.power_limit:
            self.trigger_alert(
                f"即時功率過高：{current_watt} 瓦"
            )

    def trigger_alert(self, message):
        # 記錄警報發生時間
        alert_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 建立警報紀錄
        log = f"[{alert_time}] {message}"
        self.alert_logs.append(log)
        self.notify_observers(message)

        # 顯示警報
        print("⚠️ 用電警報！")
        print(log)

        # 模擬斷電
        self.is_power_off = True
        print("🔴 已觸發模擬斷電！")

    def restore_power(self):
        # 解除模擬斷電
        self.is_power_off = False
        print("🟢 電力已恢復！")

    def get_alert_logs(self):
        # 回傳所有警報紀錄
        return self.alert_logs

class TestObserver:
    def update(self, message):
        print("觀察者收到通知：", message)

if __name__ == "__main__":
    alert = AlertObserver()
    alert.add_observer(TestObserver())

    # 模擬用電超標
    alert.check_usage(total_kwh=520, current_watt=800)

    # 顯示警報紀錄
    print("\n警報紀錄：")
    for log in alert.get_alert_logs():
        print(log)

    # 模擬恢復供電
    alert.restore_power()

    print("目前是否斷電：", alert.is_power_off)