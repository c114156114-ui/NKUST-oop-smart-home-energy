
from collections import defaultdict


class EnergyAnalyzer:

    def __init__(self, electricity_rate=3.0, carbon_factor=0.471):

        self.electricity_rate = electricity_rate
        self.carbon_factor = carbon_factor

    # 計算總用電度數
    def total_kwh(self, records):

        return round(
            sum(record["kwh"] for record in records), 3
        )

    # 前三大耗電家電排行
    def top_three(self, records):

        appliance_usage = defaultdict(float)

        for record in records:

            appliance = record["appliance"]
            appliance_usage[appliance] += record["kwh"]

        ranking = sorted(
            appliance_usage.items(),
            key=lambda item: item[1],
            reverse=True
        )[:3]

        total = self.total_kwh(records)

        return [
            {
                "rank": index + 1,
                "appliance": appliance,
                "kwh": round(kwh, 3),
                "estimated_cost": round(
                    kwh * self.electricity_rate, 2
                ),
                "percentage": round(
                    kwh / total * 100, 2
                ) if total > 0 else 0
            }
            for index, (appliance, kwh) in enumerate(ranking)
        ]

    # 待機電力浪費分析
    def standby_analysis(self, records):

        standby_records = [
            record for record in records
            if record.get("is_standby", False)
        ]

        standby_kwh = self.total_kwh(standby_records)
        total = self.total_kwh(records)

        return {
            "standby_kwh": standby_kwh,
            "standby_cost": round(
                standby_kwh * self.electricity_rate, 2
            ),
            "standby_carbon": round(
                standby_kwh * self.carbon_factor, 3
            ),
            "standby_percentage": round(
                standby_kwh / total * 100, 2
            ) if total > 0 else 0,
            "appliances": sorted(set(
                record["appliance"]
                for record in standby_records
            ))
        }

    # 整體節電比例試算
    def saving_simulation(self, records, saving_percent):

        if not 0 <= saving_percent <= 100:
            raise ValueError("節電比例必須介於0到100")

        total = self.total_kwh(records)

        saved_kwh = total * saving_percent / 100
        new_kwh = total - saved_kwh

        saved_money = saved_kwh * self.electricity_rate
        saved_carbon = saved_kwh * self.carbon_factor

        return {
            "saving_percent": saving_percent,
            "original_kwh": total,
            "new_kwh": round(new_kwh, 3),
            "saved_kwh": round(saved_kwh, 3),
            "saved_money": round(saved_money, 2),
            "saved_carbon": round(saved_carbon, 3)
        }

    # 冷氣溫度與待機節電模擬
    def simulate_ac_saving(self, records, temp_increase=0,
                           unplug_standby=False):

        if not 0 <= temp_increase <= 5:
            raise ValueError("調高溫度必須介於0到5度")

        total = self.total_kwh(records)

        ac_saved = 0
        standby_saved = 0

        for record in records:

            kwh = record["kwh"]

            # 拔除待機插頭節省的電力
            if record.get("is_standby", False):

                if unplug_standby:
                    standby_saved += kwh

            # 冷氣每調高1度，預估節省6%用電
            elif "冷氣" in record["appliance"]:

                ac_saved += kwh * temp_increase * 0.06

        saved_kwh = ac_saved + standby_saved
        new_kwh = total - saved_kwh

        saving_percent = (
            saved_kwh / total * 100
            if total > 0 else 0
        )

        return {
            "temp_increase": temp_increase,
            "unplug_standby": unplug_standby,
            "original_kwh": total,
            "new_kwh": round(new_kwh, 3),
            "ac_saved_kwh": round(ac_saved, 3),
            "standby_saved_kwh": round(standby_saved, 3),
            "saved_kwh": round(saved_kwh, 3),
            "saving_percent": round(saving_percent, 2),
            "saved_money": round(
                saved_kwh * self.electricity_rate, 2
            ),
            "saved_carbon": round(
                saved_kwh * self.carbon_factor, 3
            )
        }


# 獨立測試
if __name__ == "__main__":

    records = [
        {
            "id": 1,
            "date": "2026-12-31",
            "room": "客廳",
            "appliance": "變頻冷氣",
            "watt": 800,
            "hours": 4.5,
            "is_standby": False,
            "kwh": 3.6
        },
        {
            "id": 2,
            "date": "2026-12-31",
            "room": "廚房",
            "appliance": "冰箱",
            "watt": 150,
            "hours": 24,
            "is_standby": False,
            "kwh": 3.6
        },
        {
            "id": 3,
            "date": "2026-12-31",
            "room": "客廳",
            "appliance": "電視",
            "watt": 120,
            "hours": 5,
            "is_standby": False,
            "kwh": 0.6
        },
        {
            "id": 4,
            "date": "2026-12-31",
            "room": "客廳",
            "appliance": "電視",
            "watt": 5,
            "hours": 10,
            "is_standby": True,
            "kwh": 0.05
        }
    ]

    analyzer = EnergyAnalyzer()

    print("===== 總用電度數 =====")
    print(analyzer.total_kwh(records), "度")

    print("\n===== 前三大耗電家電 =====")

    for item in analyzer.top_three(records):

        print(
            "排名：", item["rank"],
            "家電：", item["appliance"],
            "耗電量：", item["kwh"], "度",
            "預估電費：", item["estimated_cost"], "元",
            "耗電占比：", item["percentage"], "%"
        )

    print("\n===== 待機電力分析 =====")
    standby = analyzer.standby_analysis(records)

    print("待機用電：", standby["standby_kwh"], "度")
    print("待機電費：", standby["standby_cost"], "元")
    print("待機碳排：", standby["standby_carbon"], "kg CO2e")

    print("\n===== 整體節電20%試算 =====")
    result = analyzer.saving_simulation(records, 20)

    print("節省用電：", result["saved_kwh"], "度")
    print("節省電費：", result["saved_money"], "元")
    print("減少碳排：", result["saved_carbon"], "kg CO2e")

    print("\n===== 冷氣調高2度及拔除待機插頭 =====")

    result = analyzer.simulate_ac_saving(
        records,
        temp_increase=2,
        unplug_standby=True
    )

    print("原始用電：", result["original_kwh"], "度")
    print("冷氣節電：", result["ac_saved_kwh"], "度")
    print("待機節電：", result["standby_saved_kwh"], "度")
    print("節省用電：", result["saved_kwh"], "度")
    print("節電後用電：", result["new_kwh"], "度")
    print("節電比例：", result["saving_percent"], "%")
    print("節省電費：", result["saved_money"], "元")
    print("減少碳排：", result["saved_carbon"], "kg CO2e")
