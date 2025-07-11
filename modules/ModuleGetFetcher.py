import requests
from PySide6.QtCore import QThread, Signal


class TimeFetcher(QThread):
    # 定义信号，当时间获取成功时发送时间字符串
    time_fetched = Signal(int)

    # 线程运行的方程
    def run(self):
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
        }
        # 发送请求获取时间戳
        try:
            response = requests.get("https://api.yyy001.com/api/alltime?timezone=Asia/Shanghai", headers=headers,
                                    timeout=10)
            response.raise_for_status()  # 检查请求是否成功
            if response.status_code == 200:
                data = response.json()  # 抛出 JSON 解析
                timestamp = data['data']['timestamp']
                self.time_fetched.emit(timestamp)  # 发送信号
            else:
                print("请求失败，状态码:", response.status_code)
        except Exception as e:
            print(f"时间请求失败: {e}")


class YiYanFetcher(QThread):
    yiyan_fetched = Signal(str)

    def run(self):
        try:
            response = requests.get('https://v1.hitokoto.cn')
            if response.status_code == 200:
                self.yiyan_fetched.emit(response.json()["hitokoto"])  # 发送信号
        except Exception as e:
            print(e)
