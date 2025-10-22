import numpy as np
import pandas as pd
import time
import threading
from datetime import datetime, timedelta
import json
import os


class HumiditySensor:
    """湿度传感器仿真类"""

    def __init__(self, sensor_type, error_range=2.0, response_time=8.0):
        self.type = sensor_type
        self.error_range = error_range
        self.response_time = response_time  # 响应时间(秒)
        self.last_value = 50.0
        self.calibration_offset = 0.0

    def calibrate(self, offset):
        """校准传感器"""
        self.calibration_offset = offset

    def read(self, true_value, temperature=25.0):
        """读取传感器数据，加入噪声和温度影响"""
        # 模拟响应时间
        target_value = true_value + self.calibration_offset

        # 温度影响（简化模型）
        temp_effect = 0.0
        if self.type == "soil":
            temp_effect = (temperature - 25.0) * 0.1  # 温度每变化1度，湿度读数变化0.1%

        # 传感器噪声
        noise = np.random.normal(0, self.error_range / 3)

        # 模拟响应时间效应
        alpha = 0.3  # 响应速度因子
        self.last_value = (1 - alpha) * self.last_value + alpha * (target_value + temp_effect + noise)

        return max(0, min(100, self.last_value))


class KalmanFilter:
    """卡尔曼滤波器仿真"""

    def __init__(self, process_variance=1e-5, measurement_variance=0.1):
        self.process_variance = process_variance
        self.measurement_variance = measurement_variance
        self.estimated_value = 50.0
        self.estimation_error = 1.0

    def update(self, measurement):
        """更新滤波器状态"""
        # 预测步骤
        self.estimation_error += self.process_variance

        # 更新步骤
        kalman_gain = self.estimation_error / (self.estimation_error + self.measurement_variance)
        self.estimated_value += kalman_gain * (measurement - self.estimated_value)
        self.estimation_error *= (1 - kalman_gain)

        return self.estimated_value


class WirelessModule:
    """无线传输模块仿真"""

    def __init__(self, max_distance=30.0):
        self.max_distance = max_distance
        self.connected = True
        self.packet_loss_rate = 0.05  # 5%丢包率

    def send_data(self, data, distance=0.0):
        """发送数据，考虑距离和干扰"""
        if distance > self.max_distance:
            return False

        # 距离影响信号质量
        distance_factor = min(1.0, distance / self.max_distance)
        effective_loss_rate = self.packet_loss_rate + distance_factor * 0.2

        return np.random.random() > effective_loss_rate


class HumidityTesterSim:
    """湿度测试装置主仿真类"""

    def __init__(self):
        # 初始化传感器
        self.air_sensor = HumiditySensor("air", error_range=2.0)
        self.soil_sensor = HumiditySensor("soil", error_range=3.0)
        self.temp_sensor = HumiditySensor("temperature", error_range=1.0)

        # 初始化滤波器
        self.air_filter = KalmanFilter()
        self.soil_filter = KalmanFilter()

        # 初始化无线模块
        self.wireless = WirelessModule(max_distance=35.0)

        # 报警设置
        self.air_threshold = [60, 80]
        self.soil_threshold = [30, 70]
        self.alarm_enabled = True

        # 数据记录
        self.history = []
        self.start_time = time.time()
        self.current_scenario = "agriculture"

        # 场景设置
        self.scenarios = {
            "agriculture": {
                "true_air": 75.0,
                "true_soil": 40.0,
                "temperature": 28.0,
                "description": "温室大棚场景"
            },
            "industrial": {
                "true_air": 50.0,
                "true_soil": 25.0,
                "temperature": 22.0,
                "description": "电子车间场景"
            },
            "museum": {
                "true_air": 55.0,
                "true_soil": 20.0,
                "temperature": 20.0,
                "description": "博物馆场景"
            },
            "custom": {
                "true_air": 60.0,
                "true_soil": 35.0,
                "temperature": 25.0,
                "description": "自定义场景"
            }
        }

        # 运行状态
        self.running = False
        self.simulation_thread = None

    def set_scenario(self, scenario_name, custom_params=None):
        """设置仿真场景"""
        if scenario_name in self.scenarios:
            self.current_scenario = scenario_name
            if scenario_name == "custom" and custom_params:
                self.scenarios["custom"].update(custom_params)
            return True
        return False

    def get_current_true_values(self):
        """获取当前场景的真实值"""
        scenario = self.scenarios[self.current_scenario]

        # 添加一些自然波动
        current_time = time.time() - self.start_time
        air_variation = 2.0 * np.sin(current_time / 30)  # 30秒周期
        soil_variation = 1.0 * np.sin(current_time / 45)  # 45秒周期

        true_air = scenario["true_air"] + air_variation
        true_soil = scenario["true_soil"] + soil_variation
        temperature = scenario["temperature"]

        return true_air, true_soil, temperature

    def read_sensors(self):
        """读取所有传感器数据"""
        true_air, true_soil, temperature = self.get_current_true_values()

        # 读取原始数据
        air_raw = self.air_sensor.read(true_air, temperature)
        soil_raw = self.soil_sensor.read(true_soil, temperature)
        temp_raw = self.temp_sensor.read(temperature)

        # 滤波处理
        air_filtered = self.air_filter.update(air_raw)
        soil_filtered = self.soil_filter.update(soil_raw)

        # 检查报警
        air_alarm = self.alarm_enabled and (
                air_filtered < self.air_threshold[0] or
                air_filtered > self.air_threshold[1]
        )
        soil_alarm = self.alarm_enabled and (
                soil_filtered < self.soil_threshold[0] or
                soil_filtered > self.soil_threshold[1]
        )

        # 模拟无线传输
        transmission_success = self.wireless.send_data({
            'air': air_filtered,
            'soil': soil_filtered
        }, distance=5.0)  # 假设固定距离5米

        record = {
            'timestamp': datetime.now(),
            'time': time.time() - self.start_time,
            'true_air': true_air,
            'true_soil': true_soil,
            'air_raw': air_raw,
            'air_filtered': air_filtered,
            'soil_raw': soil_raw,
            'soil_filtered': soil_filtered,
            'temperature': temp_raw,
            'air_alarm': air_alarm,
            'soil_alarm': soil_alarm,
            'transmission_success': transmission_success,
            'scenario': self.current_scenario
        }

        self.history.append(record)

        # 保持历史数据在1000条以内
        if len(self.history) > 1000:
            self.history.pop(0)

        return record

    def start_simulation(self):
        """开始仿真"""
        if not self.running:
            self.running = True
            self.simulation_thread = threading.Thread(target=self._simulation_loop, daemon=True)
            self.simulation_thread.start()

    def stop_simulation(self):
        """停止仿真"""
        self.running = False
        if self.simulation_thread:
            self.simulation_thread.join(timeout=1.0)

    def _simulation_loop(self):
        """仿真主循环"""
        while self.running:
            self.read_sensors()
            time.sleep(1)  # 每秒采集一次

    def export_data(self, filename=None):
        """导出数据到Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"humidity_data_{timestamp}.xlsx"

        try:
            df = pd.DataFrame(self.history)
            if not df.empty:
                df.to_excel(filename, index=False)
                return True, f"数据已导出到 {filename}"
            else:
                return False, "没有数据可导出"
        except Exception as e:
            return False, f"导出失败: {e}"

    def get_statistics(self):
        """获取统计信息"""
        if not self.history:
            return {}

        df = pd.DataFrame(self.history[-100:])  # 最近100个数据点

        stats = {
            'air_mean': df['air_filtered'].mean(),
            'air_std': df['air_filtered'].std(),
            'soil_mean': df['soil_filtered'].mean(),
            'soil_std': df['soil_filtered'].std(),
            'data_count': len(self.history),
            'alarm_count': df['air_alarm'].sum() + df['soil_alarm'].sum(),
            'transmission_rate': df['transmission_success'].mean() * 100
        }

        return stats

    def reset(self):
        """重置仿真"""
        self.stop_simulation()
        self.history.clear()
        self.start_time = time.time()

        # 重置滤波器
        self.air_filter = KalmanFilter()
        self.soil_filter = KalmanFilter()