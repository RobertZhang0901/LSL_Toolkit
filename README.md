# LSL Marker Toolkit

LSL (Lab Streaming Layer) 标记工具包是一个用于创建 LSL 流并向其发送标记信号的 Python 工具集。该工具包包含基础的标记发送工具和一个 Web 服务器接口，可以通过 HTTP 请求发送标记。

## 功能特点

1. **LSL Marker Tool**: 基础的 LSL 标记发送工具
2. **Web LSL Marker Server**: 可通过 HTTP 请求发送标记的 Web 服务

## 环境要求

- Python 3.6+
- pylsl 库
- 其他依赖项见 [requirements.txt](file:///F:/library/DTID/FNIR/LSL_Toolkit/requirements.txt)

## 安装步骤

1. 克隆或下载此仓库
2. 安装依赖项:
   ```
   pip install -r requirements.txt
   ```

## 使用方法

### 方法一：直接使用 LSL 标记工具

```bash
python lsl_marker_tool.py
```

这将启动一个简单的测试程序，每秒发送一个随机整数标记。

### 方法二：使用 Web LSL 标记服务器

启动 Web 服务器:
```bash
python web_lsl_marker_server.py
```

默认情况下，服务器会在 `localhost:8080` 上运行。

#### API 端点


1.**发送标记 (POST)**
   ```
   POST /send_marker
   ```
   请求体应为 JSON 格式:
   ```json
   {
     "value": 42
   }
   ```
   
   示例:
   ```bash
   curl -X POST -H "Content-Type: application/json" \
        -d '{"value": 42}' \
        http://localhost:8080/send_marker
   ```

3. **健康检查**
   ```
   GET /health
   ```
   示例:
   ```bash
   curl "http://localhost:8080/health"
   ```

## 自定义配置

### 修改 LSL 流参数

在 [lsl_marker_tool.py](file:///F:/library/DTID/FNIR/LSL_Toolkit/lsl_marker_tool.py) 中修改 `LSLMarkerTool` 的初始化参数:

```python
marker_tool = LSLMarkerTool(
    stream_name='MyStream',      # 流名称
    stream_type='Markers',       # 流类型
    channel_count=1,             # 通道数量
    channel_format='int32',      # 通道格式
    source_id='MySource'         # 源ID
)
```

### 修改 Web 服务器设置

在 [web_lsl_marker_server.py](file:///F:/library/DTID/FNIR/LSL_Toolkit/web_lsl_marker_server.py) 中修改 `start_server` 函数的参数:

```python
start_server(
    host='0.0.0.0',  # 监听所有接口
    port=9000        # 使用 9000 端口
)
```

## 故障排除

### `ImportError: No module named 'pylsl'`

请确认已安装 pylsl:
```bash
pip install pylsl
```

### 无法连接到 LSL 流

1. 确保没有防火墙阻止连接
2. 确认 LSL 流的名称和类型正确
3. 检查是否有其他程序占用了相同名称的 LSL 流

## 许可证

Copyright © 2024-2026 Jingzhe Zhang.

本软件根据GNU通用公共许可证第3版(GPLv3)发布。

根据GPLv3许可证第7条条款，当您分发软件的修改版本时，您必须遵守GPLv3许可证以及以下附加条款：

1. 使用与LSL_Toolkit或LSL Marker Toolkit不同的软件名称；
2. 在您的存储库README文件、分发网站或主题、支持文档、软件关于页面中清楚地标明您的程序基于LSL_Toolkit，并提供原始存储库的网址以及原作者信息；
3. 当您对本软件的修改仅限于添加（而不修改或删除）预设配置或预定义标记时，上述第1条限制不适用。在这种情况下，您可以继续使用原始名称编译和分发软件。
4. 此外，根据我们项目使用条款，分发软件的修改版本时，请发送带有前缀的版本号（多于两个字母，例如XX-0.0.1）到我们的统计服务器，除非您的修改符合上述第3条。

查看 [LICENSE](file:///F:/library/DTID/FNIR/LSL_Toolkit/LICENSE) 文件了解更多详情。