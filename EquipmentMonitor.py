from SensorReading import SensorReading, iso_zone
from datetime import datetime

import csv
import time
import functools
from collections.abc import Iterator


# - `audit`：装饰 `EquipmentMonitor` 的业务方法，
# 记录调用时间、方法名、执行状态和耗时到 `monitor.log`；异常时先记录异常类型和消息，再将异常原样抛出；使用 `functools.wraps`；
def audit(func):
    @functools.wraps(func)
    def wrappers(*args, **kargs):
        start_time = time.perf_counter()
        status = "SUCCESS"
        info = ""
        error_info = ""
        try:
            result = func(*args, **kargs)
            return result
        except Exception as e:
            status = "FAILED"
            error_info = f"异常类型|{type(e).__name__}|异常消息|{e}"
            raise
        finally:
            use_time = time.perf_counter() - start_time
            tt = time.strftime("%Y-%m-%d %H:%M:%S")
            name = func.__name__
            log_line = f"[{tt}] 方法：{name} | 状态：{status}|耗时{use_time:.4f}|{error_info}\n"
            with open("monitor.log", mode="a", encoding="utf-8") as f:
                f.write(log_line)

    return wrappers


class EquipmentMonitor:
    def __init__(self) -> None:
        self.data: list[SensorReading] = []
        self.errors: list[dict] = []
        self.filename: str = "report.txt"
        self.total_num: int = 0
        self.time_low: str = ""
        self.time_high: str = ""
        self.vibration_max_value: float = 0.0
        self.vibration_averge_value: float = 0.0
        self.temperature_max_value: float = 0.0
        self.temperature_averge_value: float = 0.0
        self.dd: dict = {"A": 0, "B": 0, "C": 0, "D": 0}

    def _is_value(self, dit: dict) -> bool:
        timestamp_str = dit.get("timestamp")
        temperature_str = dit.get("temperature_c")
        vibration_str = dit.get("vibration_rms_mm_s")
        if timestamp_str is None or temperature_str is None or vibration_str is None:
            return False
        try:
            ts = datetime.fromisoformat(timestamp_str)
            temp = float(temperature_str)
            vib = float(vibration_str)
            tmp = SensorReading(timestamp=ts, temperature=temp, vibration=vib)
            self.data.append(tmp)
        except (ValueError, TypeError):
            self.errors.append(dit)
            return False
        return True

    @audit
    def summarize(self, filename):
        self.total_num: int = 0
        value_num: int = 0
        self.time_low: str = ""
        self.time_high: str = ""
        self.vibration_max_value: float = 0.0
        self.vibration_averge_value: float = 0.0
        vibration_sum: float = 0.0
        self.temperature_max_value: float = 0.0
        temperature_sum: float = 0.0
        self.temperature_averge_value: float = 0.0
        self.dd: dict = {"A": 0, "B": 0, "C": 0, "D": 0}

        for raw_data in self.load_csv(filename):
            self.total_num += 1
            timestamp = str(raw_data.get("timestamp"))
            temperature = raw_data.get("temperature_c")
            vibration = raw_data.get("vibration_rms_mm_s")
            if self._is_value(raw_data):

                value_num += 1

                if self.time_low > timestamp or not self.time_low:
                    self.time_low = timestamp
                if self.time_high < timestamp or not self.time_high:
                    self.time_high = timestamp
                if vibration is not None and vibration != "" and float(vibration) <= 10:
                    self.dd[iso_zone(float(vibration))] += 1
                    vibration_sum += float(vibration)

                    self.vibration_max_value = max(
                        self.vibration_max_value, float(vibration)
                    )
                if temperature is not None and temperature != "":
                    temperature_sum += float(temperature)
                    self.temperature_max_value = max(
                        self.temperature_max_value, float(temperature)
                    )
        self.data.sort(key=lambda read: read.timestamp)
        if value_num != 0:
            vibration_averge_value = vibration_sum / value_num
        if value_num != 0:
            temperature_sum = temperature_sum / value_num
        return [
            self.total_num,
            self.time_low,
            self.time_high,
            self.vibration_max_value,
            self.vibration_averge_value,
            self.temperature_max_value,
            self.temperature_averge_value,
            self.dd,
        ]

    # def get_data(self):

    # - `detect_trends()`：在最近 6 条读数窗口内，若振动单调上升且其中 ≥3 条处于 C/D 区，或温度单调上升且其中 ≥3 条 ≥ 75 °C，则生成对应趋势描述；
    @audit
    def detect_trends(self) -> list[str]:

        trends: list[str] = []

        if not self.data:
            trends.append("当前数据为空，请先加载数据")
            return trends

        cur = self.data[-6:]

        if len(cur) < 3:
            trends.append("当前数据较少，无法判断趋势")
            return trends

        ll: int = len(cur)
        # 震动
        is_vib = all([cur[i].vibration > cur[i - 1].vibration for i in range(1, ll)])
        if is_vib:
            vib_num = sum([1 for i in range(0, ll) if cur[i].iso_zone in ("C", "D")])
            if vib_num >= 3:
                trends.append(f"当前振动较为剧烈，且有{vib_num}条数据振动较为剧烈")
            else:
                trends.append(f"当前振动呈上升趋势，但未达到剧烈振动")

        # 高温
        is_high = all(
            [cur[i].temperature > cur[i - 1].temperature for i in range(1, ll)]
        )
        if is_high:
            high_num = sum([1 for i in range(0, ll) if cur[i].is_high_temp])
            if high_num >= 3:
                trends.append(f"当前温度较高，且有{high_num}条数据处于高温")
            else:
                trends.append(f"当前温度呈上升趋势，但未达到高温环境")

        if not is_vib and not is_high:
            trends.append("当前正常")

        return trends

    # - `maintenance_advice()`：结合当前区域、当前温度和趋势，返回按优先级排列的建议（P0 立即停机 / P1 短期检修 / P2 纳入计划 / P3 常规监测）
    @audit
    def maintenance_advice(self, curent_filter="全部") -> list[str]:
        advice: list[str] = []

        if not self.data:
            advice.append("当前数据为空，请先加载数据")
            return advice
        tmp_data = []
        if curent_filter != "全部":
            tmp_data = [d for d in self.data if d.iso_zone == curent_filter]

        if not tmp_data:
            advice.append("当前区域数据为空")
            return advice

        cur = tmp_data[-1]

        # 获取近期数据用于趋势判断（至少需要3个点）
        recent = tmp_data[-6:] if len(tmp_data) >= 6 else tmp_data
        has_trend_data = len(recent) >= 3

        # 计算振动和温度的上升趋势
        vib_increasing = False
        temp_increasing = False
        if has_trend_data:
            vib_increasing = all(
                recent[i].vibration > recent[i - 1].vibration
                for i in range(1, len(recent))
            )
            temp_increasing = all(
                recent[i].temperature > recent[i - 1].temperature
                for i in range(1, len(recent))
            )

        # ========== P0: 立即停机 ==========
        if cur.is_high_temp or cur.iso_zone == "D":
            if cur.is_high_temp and cur.iso_zone == "D":
                advice.append("[P0]: 当前温度过高且振动剧烈，请立即停机")
            elif cur.is_high_temp:
                advice.append("[P0]: 当前温度过高，请立即停机")
            elif cur.iso_zone == "D":
                advice.append("[P0]: 当前振动剧烈，请立即停机")
            return advice

        # ========== P1: 短期检修（24h内择机停机） ==========
        # 触发条件：Zone C + 趋势恶化，或温度偏高但未达危险值 + 趋势恶化
        is_p1_vib = cur.iso_zone == "C" and vib_increasing
        is_p1_temp = not cur.is_high_temp and cur.temperature >= 75 and temp_increasing

        if is_p1_vib or is_p1_temp:
            reasons = []
            if is_p1_vib:
                reasons.append("振动处于C区且持续上升")
            if is_p1_temp:
                reasons.append(f"温度{cur.temperature}℃且持续上升")
            advice.append(
                f"[P1]: {'，'.join(reasons)}，建议降负荷运行并在24小时内安排检修"
            )
            return advice

        # ========== P2: 纳入计划检修（1~4周维护窗口） ==========
        # 触发条件：Zone C 但趋势平稳，或 Zone B 上段 + 趋势上升，或温度偏高但趋势平稳
        is_p2_vib = cur.iso_zone == "C" or (cur.iso_zone == "B" and vib_increasing)
        is_p2_temp = cur.temperature >= 75 and not temp_increasing

        if is_p2_vib or is_p2_temp:
            reasons = []
            if cur.iso_zone == "C":
                reasons.append("振动处于C区")
            elif cur.iso_zone == "B" and vib_increasing:
                reasons.append("振动处于B区但呈上升趋势")
            if cur.temperature >= 75:
                reasons.append(f"温度{cur.temperature}℃偏高")
            advice.append(f"[P2]: {'，'.join(reasons)}，建议加密监测并纳入近期计划检修")
            return advice

        # ========== P3: 常规监测 ==========
        # 兜底：Zone A/B 且无恶化趋势，温度正常
        advice.append("[P3]: 设备状态正常，保持常规监测周期即可")
        return advice

    # @audit
    @audit
    def load_csv(self, filename) -> Iterator[dict[str, str | None]]:
        with open(filename, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for line in reader:
                yield line

    # - `write_report(filename)`：把统计结果和建议写入文本报告
    @audit
    def write_report(self, filename):
        if self.total_num == 0:
            raise ValueError("有效数据条数为0，无法生成统计报告")

        total_num, t_low, t_high, v_max, v_avg, t_max, t_avg, dd = (
            self.total_num,
            self.time_low,
            self.time_high,
            self.vibration_max_value,
            self.vibration_averge_value,
            self.temperature_max_value,
            self.temperature_averge_value,
            self.dd,
        )
        advice = self.maintenance_advice()
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(40 * "=" + "\n")
                f.write(10 * " " + "工业设备监控数据报告\n")
                cur_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(10 * " " + f"生成时间:{cur_time}\n")
                f.write(40 * "=" + "\n")
                f.write("\n")
                f.write("【一、 数据统计摘要】\n")
                f.write(f"-原始总数据条数：{total_num}\n")
                f.write(f"-有效总数据条数：{total_num-len(self.errors)}\n")
                f.write(f"-异常数据条数：{len(self.errors)}\n")
                f.write(f"-检测时间范围：{t_low} 至 {t_high}\n")

                f.write("\n")

                f.write("【二、 核心指标分析】\n")
                f.write(
                    f"- 温度 (°C)   -> 最大值: {float(t_max):.2f} | 平均值: {float(t_avg):.2f}\n"
                )
                f.write(
                    f"- 振动 (mm/s) -> 最大值: {float(v_max):.2f} | 平均值: {float(v_avg):.2f}\n"
                )
                f.write(
                    f"- 振动区域分布: A区: {(dd['A']/total_num)*100:.2f}% | B区: {(dd['B']/total_num)*100:.2f}% | C区: {(dd['C']/total_num)*100:.2f}% | D区: {(dd['D']/total_num)*100:.2f}%"
                )
                f.write("\n\n")
                f.write("【三、 维护建议 (按优先级)】\n")
                f.write(f"{advice[0]}\n")
                f.write("\n")
                if len(self.errors) >= 5:
                    f.write("【四、 异常数据记录 (前5条)】\n")
                    for i in range(5):
                        f.write(f"发现异常行,{self.errors[i]}\n")
                    f.write(f"...还有{len(self.errors)-5}条数据未显示\n")
                else:
                    f.write("【四、 异常数据记录】\n")
                    for i in range(len(self.errors)):
                        f.write(f"发现异常行,{self.errors[i]}\n")

                f.write(40 * "=" + "\n")
                f.write(10 * " " + "报告结束\n")
                f.write(40 * "=" + "\n")
        except Exception as e:
            raise
        print("数据写入报告")


# timestamp,temperature_c,vibration_rms_mm_s
# 2025-06-01 00:00:00,42.1,1.62
# 2025-06-01 01:00:00,42.8,1.58
# 2025-06-01 02:00:00,44.7,1.54
# 2025-06-01 03:00:00,45.6,1.59
# 2025-06-01 04:00:00,45.2,1.37
if __name__ == "__main__":
    tmp = EquipmentMonitor()
    # t1 = SensorReading(datetime.fromisoformat("2025-06-01 00:00:00"), 42.1, 1.62)
    # t2 = SensorReading(datetime.fromisoformat("2025-06-01 01:00:00"), 77, 1.69)
    # t3 = SensorReading(datetime.fromisoformat("2025-06-01 02:00:00"), 78, 4.1)
    # t4 = SensorReading(datetime.fromisoformat("2025-06-01 03:00:00"), 79, 4.2)
    # t5 = SensorReading(datetime.fromisoformat("2025-06-01 04:00:00"), 140, 4.3)
    # t6 = SensorReading(datetime.fromisoformat("2025-06-01 04:00:00"), 141, 1.62)
    # tmp.data.append(t1)
    # tmp.data.append(t2)
    # tmp.data.append(t3)
    # tmp.data.append(t4)
    # tmp.data.append(t5)
    # tmp.data.append(t6)
    # print(tmp.data)
    # print(tmp.summarize())s
    # print(tmp.detect_trends())
    # write_report(tmp)
