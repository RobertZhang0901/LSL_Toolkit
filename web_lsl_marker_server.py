#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Web LSL Marker Server

该脚本创建一个LSL会话，并启动一个Web服务器来监听特定格式的网络请求，
然后将这些请求转换为LSL标记信号。
"""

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

import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from typing import Union
import threading

try:
    from lsl_marker_tool import LSLMarkerTool
except ImportError:
    print("错误: 找不到lsl_marker_tool模块，请确保它在同一目录下。")
    exit(1)


class WebLSLMarkerHandler(BaseHTTPRequestHandler):
    """处理HTTP请求的处理器类"""

    def do_GET(self):
        """处理GET请求"""
        # 解析URL和查询参数
        parsed_path = urlparse(self.path)
        query_params = parse_qs(parsed_path.query)
        
        # 处理不同的端点
        if parsed_path.path == '/send_marker':
            self.handle_send_marker(query_params)
        elif parsed_path.path == '/health':
            self.handle_health_check()
        else:
            self.handle_not_found()

    def do_POST(self):
        """处理POST请求"""
        # 解析URL
        parsed_path = urlparse(self.path)
        
        # 获取请求体内容
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        # 处理不同的端点
        if parsed_path.path == '/send_marker':
            self.handle_send_marker_post(post_data)
        else:
            self.handle_not_found()

    def handle_send_marker(self, query_params):
        """处理发送标记的GET请求"""
        try:
            # 从查询参数中提取标记值
            if 'value' not in query_params:
                self.send_error_response(400, "缺少必需的'value'参数")
                return
                
            marker_value = query_params['value'][0]
            
            # 尝试将标记值转换为整数，如果失败则保持为字符串
            try:
                marker_value = int(marker_value)
            except ValueError:
                pass  # 保持为字符串
                
            # 发送标记
            self.server.marker_tool.send_marker(marker_value)
            
            # 返回成功响应
            response_data = {
                "status": "success",
                "message": f"标记 '{marker_value}' 已发送",
                "timestamp": time.time()
            }
            
            self.send_json_response(200, response_data)
            
        except Exception as e:
            self.send_error_response(500, f"内部服务器错误: {str(e)}")

    def handle_send_marker_post(self, post_data):
        """处理发送标记的POST请求"""
        try:
            # 解析JSON数据
            data = json.loads(post_data.decode('utf-8'))
            
            # 检查必需字段
            if 'value' not in data:
                self.send_error_response(400, "缺少必需的'value'字段")
                return
                
            marker_value = data['value']
            
            # 发送标记
            self.server.marker_tool.send_marker(marker_value)
            
            # 返回成功响应
            response_data = {
                "status": "success",
                "message": f"标记 '{marker_value}' 已发送",
                "timestamp": time.time()
            }
            
            self.send_json_response(200, response_data)
            
        except json.JSONDecodeError:
            self.send_error_response(400, "无效的JSON格式")
        except Exception as e:
            self.send_error_response(500, f"内部服务器错误: {str(e)}")

    def handle_health_check(self):
        """处理健康检查请求"""
        response_data = {
            "status": "healthy",
            "message": "Web LSL Marker Server正在运行",
            "timestamp": time.time()
        }
        self.send_json_response(200, response_data)

    def handle_not_found(self):
        """处理未找到的路径"""
        self.send_error_response(404, "未找到指定的端点")

    def send_json_response(self, status_code: int, data: dict):
        """发送JSON响应"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')  # 允许跨域
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def send_error_response(self, status_code: int, message: str):
        """发送错误响应"""
        response_data = {
            "status": "error",
            "message": message,
            "timestamp": time.time()
        }
        self.send_json_response(status_code, response_data)

    def log_message(self, format, *args):
        """重写日志消息方法，添加时间戳"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")


class WebLSLMarkerServer(HTTPServer):
    """自定义HTTP服务器类"""

    def __init__(self, server_address, handler_class, marker_tool):
        super().__init__(server_address, handler_class)
        self.marker_tool = marker_tool


def start_server(host: str = 'localhost', port: int = 8080):
    """启动Web服务器"""
    # 创建LSL标记工具实例
    print("正在初始化LSL标记工具...")
    marker_tool = LSLMarkerTool()
    
    if not marker_tool.lsl_available:
        print("错误: LSL不可用，请确保已正确安装pylsl库")
        return
    
    # 创建并启动服务器
    server_address = (host, port)
    httpd = WebLSLMarkerServer(server_address, WebLSLMarkerHandler, marker_tool)
    
    print(f"正在启动Web LSL标记服务器...")
    print(f"服务器地址: http://{host}:{port}")
    print("支持的端点:")
    print("  GET  /send_marker?value=<标记值>  - 发送标记")
    print("  POST /send_marker                  - 发送标记 (JSON)")
    print("  GET  /health                       - 健康检查")
    print("\n按Ctrl+C停止服务器")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭服务器...")
    finally:
        marker_tool.close()
        print("服务器已关闭")


def main():
    """主函数"""
    print("Web LSL Marker Server")
    print("=" * 30)
    
    # 启动服务器
    start_server()


if __name__ == "__main__":
    main()