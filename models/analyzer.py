
from collections import defaultdict


class EnergyAnalyzer:

    def __init__(self, electricity_rate=3.0, carbon_factor=0.47):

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

    # 節電滑桿試算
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


# 獨立測試
if __name__ == "__main__":

    records = [
        {
            "id": 1,
            "date": "2026-12-19",
            "room": "客廳",
            "appliance": "變頻冷氣",
            "watt": 800,
            "hours": 4.5,
            "is_standby": False,
            "kwh": 3.6
        },
        {
            "id": 2,
            "date": "2026-12-19",
            "room": "廚房",
            "appliance": "冰箱",
            "watt": 150,
            "hours": 24,
            "is_standby": False,
            "kwh": 3.6
        },
        {
            "id": 3,
            "date": "2026-12-19",
            "room": "客廳",
            "appliance": "電視",
            "watt": 120,
            "hours": 5,
            "is_standby": False,
            "kwh": 0.6
        },
        {
            "id": 4,
            "date": "2026-12-19",
            "room": "客廳",
            "appliance": "電視",
            "watt": 5,
            "hours": 10,
            "is_standby": True,
            "kwh": 0.05
        }
    ]

    analyzer = EnergyAnalyzer()

    print("總用電度數：")
    print(analyzer.total_kwh(records))

    print("\n前三大耗電家電：")
    for item in analyzer.top_three(records):
        print(item)

    print("\n待機電力分析：")
    print(analyzer.standby_analysis(records))

    print("\n節電20%試算：")
    print(analyzer.saving_simulation(records, 20))
