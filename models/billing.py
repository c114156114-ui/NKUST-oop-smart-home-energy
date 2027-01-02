
from abc import ABC, abstractmethod


# 電費計算策略介面
class BillingStrategy(ABC):

    @abstractmethod
    def calculate(self, kwh, is_summer=False, peak_ratio=0.5):
        pass


# 累進電價策略
class TieredBilling(BillingStrategy):

    def calculate(self, kwh, is_summer=False, peak_ratio=0.5):

        if kwh < 0:
            raise ValueError("用電度數不可小於0")

        limits = [120, 210, 170, 200, 300, float("inf")]

        if is_summer:
            rates = [1.78, 2.55, 3.80, 5.14, 6.44, 8.86]
        else:
            rates = [1.78, 2.26, 3.13, 4.24, 5.27, 7.03]

        total = 0
        remaining = kwh

        for limit, rate in zip(limits, rates):
            units = min(remaining, limit)
            total += units * rate
            remaining -= units

            if remaining <= 0:
                break

        return round(total, 2)


# 簡易二段式時間電價策略
class TimeOfUseBilling(BillingStrategy):

    def calculate(self, kwh, is_summer=False, peak_ratio=0.5):

        if kwh < 0:
            raise ValueError("用電度數不可小於0")

        if not 0 <= peak_ratio <= 1:
            raise ValueError("尖峰比例必須介於0到1")

        if is_summer:
            peak_rate = 5.16
            off_peak_rate = 2.06
        else:
            peak_rate = 4.93
            off_peak_rate = 1.99

        peak_kwh = kwh * peak_ratio
        off_peak_kwh = kwh * (1 - peak_ratio)

        basic_fee = 75
        extra_fee = max(0, kwh - 2000) * 1.04

        total = (
            basic_fee
            + peak_kwh * peak_rate
            + off_peak_kwh * off_peak_rate
            + extra_fee
        )

        return round(total, 2)


# 電費計算管理類別
class BillingCalculator:

    def __init__(self, strategy):
        self.strategy = strategy

    def set_strategy(self, strategy):
        self.strategy = strategy

    def calculate(self, kwh, is_summer=False, peak_ratio=0.5):
        return self.strategy.calculate(
            kwh, is_summer, peak_ratio
        )


# 比較兩種電價
def compare_billing(kwh, is_summer=False, peak_ratio=0.5):

    tiered = TieredBilling().calculate(kwh, is_summer)

    time_of_use = TimeOfUseBilling().calculate(
        kwh, is_summer, peak_ratio
    )

    if tiered < time_of_use:
        recommended = "累進電價"
    elif time_of_use < tiered:
        recommended = "時間電價"
    else:
        recommended = "兩者相同"

    return {
        "tiered_cost": tiered,
        "time_of_use_cost": time_of_use,
        "recommended": recommended,
        "saving": round(abs(tiered - time_of_use), 2)
    }


# 獨立測試
if __name__ == "__main__":

    result = compare_billing(
        kwh=500,
        is_summer=True,
        peak_ratio=0.3
    )

    print("累進電價：", result["tiered_cost"], "元")
    print("時間電價：", result["time_of_use_cost"], "元")
    print("推薦方案：", result["recommended"])
    print("可節省：", result["saving"], "元")
