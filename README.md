# RiskDialogue

**从风险感知到风险实现：上市公司业绩说明会中的风险沟通与风险预测**

——基于机器学习与大语言模型的比较研究

[研究框架与实验设计](研究框架.md) · [本地数据要求](data/README.md)

项目关注投资者提出的风险、管理层主动披露的风险，以及问答中未获充分解释的事项。第一阶段已完成数据转换与关联检查，预测结果尚待验证。

## 复现第一阶段

准备有使用权限的数据后，在项目根目录执行以下命令。转换器适配本研究使用的内联字符串 XLSX 导出格式，默认启用五个工作进程。已有同名 Parquet 和 JSON 时跳过转换。重新生成前备份 data/clean。

```shell
python -m pip install -r requirements.txt
python 01_data_processing/stage1.py
python 01_data_processing/link.py
python 01_data_processing/audit.py
python 01_data_processing/daily.py
```

link.py 依据股票代码、报告期、问题序号和原文核对句子。audit.py 检查键及数据完整性。daily.py 校验日行情和文本压缩包。

## 目录

- 01_data_processing 保存清洗和检查脚本。
- 02_text_analysis、03_machine_learning、04_llm 分别预留给标注、传统模型、大模型实验。
- 05_empirical_analysis 和 06_visualization 预留给统计检验与绘图。
- data 存放本地数据。公开仓库仅提供格式说明。paper、picture 和 output 仅在本地使用。

## 文本试验与台式机推理

在项目根目录运行 python 02_text_analysis/pilot.py 生成开发样本，再运行 python 02_text_analysis/blind60.py 生成独立盲测表。后者不会覆盖已有文件。人工时间上限为两小时，按 [限时盲测](02_text_analysis/限时盲测.md) 执行。输出仅保存在本地 output 下。

笔记本已配置 SSH 别名 desktop 且台式机 Ollama 已安装 deepseek-r1:14b 时，运行 python 04_llm/desktop_check.py。脚本通过临时 SSH 隧道将本机 127.0.0.1 的 21434 端口转发到台式机回环地址的 11434 端口，测试一条虚构问答并显示模型显存用量。该脚本不读取研究数据。
