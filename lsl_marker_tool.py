#
# LSL Marker Toolkit - A tool for sending Lab Streaming Layer (LSL) markers
# Copyright (C) 2026 LSL Toolkit Team
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# Additional Terms per Section 7 of GPL Version 3:
# Any modified version of this software must comply with the additional terms
# listed in the original LICENSE file in this repository.
#
import time
import sys
import random
from typing import Union


class LSLMarkerTool:
    """
    LSL标记工具类
    
    此类封装了LSL流的创建和标记发送功能，可作为独立工具使用。
    """

    def __init__(self, stream_name: str = 'Trigger', stream_type: str = 'Markers',
                 channel_count: int = 1, channel_format: str = 'int32',
                 source_id: str = 'MarkerTool'):
        """
        初始化LSL标记工具
        
        参数:
        - stream_name: 流名称
        - stream_type: 流类型
        - channel_count: 通道数量
        - channel_format: 通道格式
        - source_id: 源ID
        """
        try:
            from pylsl import StreamInfo, StreamOutlet
            self.lsl_available = True
        except ImportError:
            print("错误: 未安装pylsl库。请运行 'pip install pylsl' 安装。")
            self.lsl_available = False
            return

        # 创建流信息对象
        self.stream_info = StreamInfo(
            name=stream_name,
            type=stream_type,
            channel_count=channel_count,
            channel_format=channel_format,
            source_id=source_id
        )
        
        # 创建流出口
        self.outlet = StreamOutlet(self.stream_info)
        print(f"LSL流已创建: {stream_name} ({stream_type})")

    def send_marker(self, marker: Union[int, str, list]):
        """
        发送标记
        
        参数:
        - marker: 要发送的标记，可以是整数、字符串或列表
        """
        if not self.lsl_available:
            print("LSL不可用，无法发送标记")
            return
            
        try:
            # 如果是单个整数或字符串，转换为列表形式
            if isinstance(marker, (int, str)):
                marker_data = [marker]
            else:
                marker_data = marker
                
            # 推送样本
            self.outlet.push_sample(marker_data)
            print(f"标记已发送: {marker_data}")
            
        except Exception as e:
            print(f"发送标记时出错: {e}")

    def send_marker_with_timestamp(self, marker: Union[int, str, list], timestamp: float = None):
        """
        发送带时间戳的标记
        
        参数:
        - marker: 要发送的标记
        - timestamp: 时间戳（可选，默认为当前时间）
        """
        if not self.lsl_available:
            print("LSL不可用，无法发送标记")
            return
            
        try:
            # 如果是单个整数或字符串，转换为列表形式
            if isinstance(marker, (int, str)):
                marker_data = [marker]
            else:
                marker_data = marker
                
            # 推送样本（带时间戳）
            self.outlet.push_sample(marker_data, timestamp)
            print(f"标记已发送: {marker_data} (时间戳: {timestamp})")
            
        except Exception as e:
            print(f"发送标记时出错: {e}")

    def close(self):
        """
        关闭LSL流
        """
        if self.lsl_available:
            print("LSL流已关闭")


def main():
    """
    主函数 - 持续发送随机数字标记
    """
    print("LSL Marker Tool - 随机数字标记发送工具")
    print("=" * 40)
    
    # 创建标记工具实例
    marker_tool = LSLMarkerTool()
    
    if not marker_tool.lsl_available:
        sys.exit(1)
    
    print("\n开始持续发送随机数字标记 (按 Ctrl+C 停止):")
    
    try:
        while True:
            # 生成1-100之间的随机整数作为标记
            random_marker = random.randint(1, 100)
            marker_tool.send_marker(random_marker)
            time.sleep(1)  # 每秒发送一次
    except KeyboardInterrupt:
        print("\n程序已被用户中断")
    finally:
        marker_tool.close()
        print("\n程序结束!")


if __name__ == "__main__":
    main()