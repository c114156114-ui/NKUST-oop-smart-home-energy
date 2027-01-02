
from abc import ABC, abstractmethod


# 情境狀態介面
class SceneState(ABC):

    name = ""

    @abstractmethod
    def get_ratio(self, appliance):
        pass


# 居家模式
class HomeState(SceneState):

    name = "居家模式"

    def get_ratio(self, appliance):
        return 1.0


# 外出模式
class AwayState(SceneState):

    name = "外出模式"

    def get_ratio(self, appliance):

        if appliance == "冰箱":
            return 1.0

        return 0.0


# 睡眠模式
class SleepState(SceneState):

    name = "睡眠模式"

    def get_ratio(self, appliance):

        if appliance == "冰箱":
            return 1.0

        if "冷氣" in appliance:
            return 0.6

        if appliance == "電風扇":
            return 0.5

        return 0.0


# 情境管理類別
class SceneManager:

    def __init__(self):
        self.state = HomeState()

    def set_state(self, state):
        self.state = state

    def set_scene(self, scene):

        states = {
            "home": HomeState(),
            "away": AwayState(),
            "sleep": SleepState()
        }

        if scene not in states:
            raise ValueError("無效的情境模式")

        self.set_state(states[scene])

    def simulate(self, records, electricity_rate=3.0):

        original_kwh = 0
        simulated_kwh = 0
        details = []

        for record in records:

            appliance = record["appliance"]
            kwh = record["kwh"]

            ratio = self.state.get_ratio(appliance)
            new_kwh = kwh * ratio

            original_kwh += kwh
            simulated_kwh += new_kwh

            details.append({
                "appliance": appliance,
                "original_kwh": round(kwh, 3),
                "simulated_kwh": round(new_kwh, 3),
                "saved_kwh": round(kwh - new_kwh, 3)
            })

        saved_kwh = original_kwh - simulated_kwh

        saving_percent = (
            saved_kwh / original_kwh * 100
            if original_kwh > 0 else 0
        )

        return {
            "scene": self.state.name,
            "original_kwh": round(original_kwh, 3),
            "simulated_kwh": round(simulated_kwh, 3),
            "saved_kwh": round(saved_kwh, 3),
            "saved_money": round(
                saved_kwh * electricity_rate, 2
            ),
            "saving_percent": round(saving_percent, 2),
            "details": details
        }


# 獨立測試
if __name__ == "__main__":

    records = [
        {
            "appliance": "變頻冷氣",
            "kwh": 3.6
        },
        {
            "appliance": "冰箱",
            "kwh": 3.6
        },
        {
            "appliance": "電視",
            "kwh": 0.6
        },
        {
            "appliance": "電風扇",
            "kwh": 0.4
        }
    ]

    manager = SceneManager()

    for scene in ["home", "away", "sleep"]:

        manager.set_scene(scene)
        result = manager.simulate(records)

        print("\n情境：", result["scene"])
        print("原始用電：", result["original_kwh"], "度")
        print("模擬用電：", result["simulated_kwh"], "度")
        print("節省用電：", result["saved_kwh"], "度")
        print("節電比例：", result["saving_percent"], "%")
        print("節省金額：", result["saved_money"], "元")
