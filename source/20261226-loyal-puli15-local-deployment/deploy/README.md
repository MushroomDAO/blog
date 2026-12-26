# Loyal Puli 1.5：本地安装准备包

本包来自 Mycelium Protocol 的部署研究，优先支持原生 Apple Silicon macOS。

**当前状态：只完成运行时与合成测试；没有下载检查点、没有整模推理。** 检测到的工作区机器是 M4/16GiB，系统卷约5GiB空闲，因此安装被磁盘门禁拦截。用户未确认目标是否为这台机器，其他设备需按硬件重新选路线。

## Mac安装

需要原生arm64 Python3.11+。本包采用至少16GiB物理内存和安装前20GiB空闲磁盘的保守门槛，均不是官方最低配置声明。依赖实际在Python3.12.14/macOS26.6.2上准备和验证。

在此目录执行：

```bash
python3 preflight.py "$HOME/Models/loyal-puli-1.5"
bash install-mac.sh "$HOME/Models/loyal-puli-1.5"
```

空间足够的外接SSD可作为安装目标，例如已存在的挂载卷中的目录。脚本检查目标路径所在卷，不会自动清理数据或启动后台服务。不要照抄不存在的卷名。

安装器创建：

- `.venv/`：锁定版本的运行环境。
- `model/`：固定revision的官方模型目录。
- `cache/`：该安装使用的Hugging Face缓存。
- `launcher/`和`run-mac.sh`：校验与受限启动入口。

安装器下载约6.98GB的完整模型包并验证清单；本轮因空间不足，未执行到这些步骤。`run-mac.sh`是安装后根目录中的启动脚本，不能直接把本仓库内的模板当作已经安装好的实例运行。

```bash
bash "$HOME/Models/loyal-puli-1.5/run-mac.sh" \
  "用一句话解释为什么冰会浮在水上。" --max-tokens 512 --strength low
```

默认模板化输入不超过2048tokens，默认生成512tokens。生成包含思考过程，如果没有最终回答，在资源允许时可将生成预算增至1024；不要先把输入拉到131K。它是单次CLI，不维护多轮会话，也不执行工具。

运行前再次核对SHA256清单会读一遍模型文件；不要把这一阶段耗时与纯生成吞吐混在一起。校验失败应停止排查。原始文件为专用格式，不要直接交给通用MLX-LM/Ollama加载器。

## 后续API路线（未构建验证）

官方另提供约7.6GB的TQ1_G GGUF，需要llama.cpp **b13449**和该仓库的补丁。它的CPU/Metal支持不代表所有GUI或CUDA后端都已支持。请按固定版本官方说明构建，不在已有重要工作树里直接切版本或打补丁。

来源：
https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B-GGUF/tree/1942c4667ec1ac4ba2c64513739f3b99390ab983

服务首先只绑定127.0.0.1，使用小上下文和单请求。模型自身默认推理强度可能是xhigh，调用API时显式使用：

```json
{"chat_template_kwargs":{"reasoning_effort":"low"}}
```

终端推理、HTTP服务、客户端、多轮状态与工具执行是不同层次。模型产生工具调用后，仍需宿主校验参数、执行允许的函数并回传结果。本准备包没有实现工具执行器或生产API认证。

## 许可和版本

原始包：`LoyalAI/Loyal-Puli-1.5-30B`

固定revision：`0a1513241ed08e53fcc3e6695f7bb0b69249c4a4`

Loyal修改部分使用NAL1.0，含模型署名和Anthropic/Claude自动化集成限制；基础模型另有Apache2.0和使用政策。正式使用前查看上游条款。运行入口展示：Powered by Loyal Puli 1.5 by Loyal。

## 已做与未做的验证

已做：官方CLI帮助入口、3组合成Metal矩阵路径与独立NumPy参考、tokenizer及推理/工具模板、Shell语法、低磁盘安装中止、缺权重及空提示中止。

未做：完整模型下载、端到端安装成功、问答、实际工具调用、整模峰值内存/吞吐、长上下文、TQ1_G构建、CUDA或API服务。本机测试不等于官方M5 Max短样例的性能复现。
