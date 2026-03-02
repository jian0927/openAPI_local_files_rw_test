# openAPI_local_files_rw_test

这是一个本地文件读写 OpenAPI 服务测试项目（FastAPI）。

它提供两个接口：

- `POST /write_file`：在指定根目录下写入文本文件
- `POST /read_file`：读取指定根目录下的文本文件

服务端会强制把所有文件操作限制在一个“允许的根目录”内，避免越权访问（禁止绝对路径、禁止 UNC、禁止 `..` 逃逸）。

## 安装

在本目录下执行：

```powershell
uv venv
.venv\Scripts\activate
uv pip install -e .
```

## 启动

```powershell
uv run openapi_local_files_rw_test
```

服务默认监听：

- `http://0.0.0.0:8001`

OpenAPI 文档地址：

- `http://127.0.0.1:8001/docs`
- `http://127.0.0.1:8001/openapi.json`

如果你要把这个 OpenAPI 文档导入到 Dify，建议先设置一个“Dify 能访问到的对外 Base URL”（OpenAPI `servers` 字段会使用它）：

## 给 Dify 使用的推荐操作流程（重要）

如果你在 Dify 里测试工具时看到它请求 `http://127.0.0.1:8001/...` 并报错（重试失败 / connection refused），这通常是因为：

- Dify 在 Docker 容器里运行，容器内的 `127.0.0.1` 指向容器自身，而不是宿主机
- 你的 OpenAPI 文档 `servers[0].url` 仍然是 `http://127.0.0.1:8001`

请按下面步骤操作，确保 Dify 最终会请求到正确的地址（例如 `host.docker.internal` 或宿主机内网 IP）：

### 1) 在启动服务之前设置对外 Base URL

如果你用的是 **PowerShell**：

```powershell
$env:OPENAPI_PUBLIC_BASE_URL = "http://host.docker.internal:8001"
```

如果你用的是 **cmd/conda 终端**：

```bat
set OPENAPI_PUBLIC_BASE_URL=http://host.docker.internal:8001
```

如果 `host.docker.internal` 在你的环境不可用，可以改成宿主机内网 IP，例如：

```text
http://192.168.1.7:8001
```

### 2) 重启服务（必须）

环境变量会影响 OpenAPI 文档的 `servers` 字段，必须重启服务才会生效：

```powershell
uv run openapi_local_files_rw_test
```

### 3) 验证 openapi.json 是否生效

在宿主机打开：

- `http://127.0.0.1:8001/openapi.json`

确认至少满足两点：

- **openapi 版本**显示为 `3.0.3`（而不是 `3.1.0`）
- **servers.url** 显示为你设置的 `OPENAPI_PUBLIC_BASE_URL`（而不是 `http://127.0.0.1:8001`）

如果你看到仍是旧值，说明服务没有重启到最新配置/最新代码（请先停掉旧进程再启动）。

### 4) 在 Dify 里重新导入/刷新工具（非常关键）

Dify 往往会缓存导入时的 OpenAPI 文档内容（包括 `servers`）。
当你修改了 `servers.url` 之后，请在 Dify 中：

- 删除旧的 OpenAPI 工具后重新导入
- 或者点击“同步/刷新 schema”（如果有这个功能）

```powershell
$env:OPENAPI_PUBLIC_BASE_URL = "http://host.docker.internal:8001"
```

然后重启服务，再用这个地址导入：

```text
http://host.docker.internal:8001/openapi.json
```

## 根目录限制（重要）

默认允许读写的根目录为：

```text
C:\Users\92917\myPC\file\工作\工作智能体\dify_script\openAPI_local_files_rw_test\my_files
```

你也可以通过环境变量覆盖：

```powershell
$env:OPENAPI_FILES_ROOT_DIR = "C:\\path\\to\\allowed\\dir"
```

## Dify 如何接入（OpenAPI）

如果你希望在 Dify 中用 OpenAPI 方式接入（而不是 MCP 插件），通常流程是：

1. 启动本服务，并确保 Dify 所在环境能访问到该 URL。
2. 在 Dify 的“工具 / API”相关功能中导入 OpenAPI 文档（URL 或文件）。
3. 让 Dify 生成/识别接口为工具，然后在智能体中启用。

### 在 Dify 中创建自定义工具（推荐做法）

1. 在本机浏览器打开：

   - `http://host.docker.internal:8001/openapi.json`

   将返回的 OpenAPI JSON **完整复制**。

2. 在 Dify 后台进入：

   - “工具” -> “自定义工具”（或 OpenAPI/Swagger 导入相关入口）

   选择 OpenAPI/Swagger 方式创建，并把上一步复制的 JSON 粘贴进去保存。

3. 在工具详情页先使用 Dify 自带的“测试”功能测试：

   - `write_file_endpoint_write_file_post`
   - `read_file_endpoint_read_file_post`

   确认能写入并读回内容后再进入下一步。

### 在 Dify 流程图中使用（Agent 节点 + FunctionCalling）

1. 在 Dify 的“工作流/流程图”里拖入一个 **Agent** 节点。
2. 将 Agent 节点的策略选择为 **FunctionCalling**。
3. 在 Agent 节点的“工具列表”里勾选你刚创建的自定义工具（会出现上述两个接口工具）。
4. 配置 Agent 的：

   - `instruction`：描述什么时候该调用读/写文件工具
   - `query`：用户问题/输入

完成后运行流程，智能体就会在需要时自动选择并调用这些工具。

常见的导入 URL：

```text
http://host.docker.internal:8001/openapi.json
```

如果 Dify 跑在 Docker 容器里，`127.0.0.1` / `localhost` 指向的是容器自身，不是宿主机；请使用 `host.docker.internal` 或宿主机内网 IP。
