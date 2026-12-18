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
