# 本地数据

在本目录直接放置获授权的原始文件，保留导出文件的原始英文列名、字段说明行和单位行。压缩包内的 Excel 放在包根目录。

| 文件 | 关键内容 |
|---|---|
| 公司互动情况表所有.zip | PES_Interaction.xlsx |
| 句子基础明细表.zip | PES_SentenceBasDetail.xlsx 及编号 1、2、3 的分片 |
| FS_Combas.xlsx、FS_Comins.xlsx | 资产负债表与利润表 |
| 两个财报 ZIP | 分别包含 FS_Comscfd.xlsx、IAR_Rept.xlsx |
| STK_Violation_Main.xlsx | 违规事件公告 |
| daily_panel/year=YYYY/data_0.parquet | 2016 至 2025 年度分区。日行情字段见 daily.py |

清洗结果放在 clean 下。stock 保留前导零，period 为报告期，meeting_date 为会议日，published 为财报公布日。未答记录不赋负面语调。qa_row 对应原互动表的 Excel 行号。仅用通过原文核验的关联，未匹配句子不能按零风险处理。财务报表保留合并口径，注意差错更正日和公告日的区别。
