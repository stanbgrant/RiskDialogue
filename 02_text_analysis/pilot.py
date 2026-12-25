"""年度问答探索样本。运行时保留已填写的标注文件。"""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
data = root / "data/clean"
out = root / "output/pilot01"
out.mkdir(parents=True, exist_ok=True)
topics = {
    "盈利": "净利润|亏损|毛利率|盈利|业绩下滑|业绩下降|增收不增利",
    "偿债": "负债|偿债|债务|短债|借款|债券到期|违约",
    "现金流": "现金流|应收账款|应收款|回款|坏账|资金链|资金周转",
}
key = ["stock", "period"]
qa = pd.read_parquet(data / "PES_Interaction.parquet", columns=key + [
    "meeting_date", "QuestionRank", "QuestionContent", "AnswerContent", "answered"])
qa["qa_row"] = qa.index + 4
reports = pd.read_parquet(data / "IAR_Rept.parquet")
annual = reports.loc[reports.Reptyp.astype(str).isin(["4","4.0"]), key + ["published"]]
df = qa.merge(annual, on=key, validate="m:1").query("meeting_date >= published").copy()
df["报告年"] = df.period.dt.year
for side, col in [("问", "QuestionContent"), ("答", "AnswerContent")]:
    df[side] = ""
    for name, regex in topics.items():
        df.loc[df[col].str.contains(regex, na=False), side] += name + " "
    df[side] = df[side].str.strip()
q, a = df.问.ne(""), df.答.ne("")
df["分层"] = "均未命中"
df.loc[q, "分层"] = "仅问命中"
df.loc[a, "分层"] = "仅答命中"
df.loc[q & a, "分层"] = "双侧命中"
counts = pd.crosstab(df.报告年, df.分层, margins=True)
print(counts, df.groupby(key + ["meeting_date"]).ngroups, df.stock.nunique())
counts.to_csv(out / "年度筛查.csv", encoding="utf-8-sig")
base = df.sample(100, random_state=42).assign(来源="随机")
extra = df.drop(base.index).groupby("分层").sample(25, random_state=42).assign(来源="补充")
sample = pd.concat([base, extra]).sample(frac=1, random_state=42).reset_index(drop=True)
sample["编号"] = sample.index + 1
assert sample.qa_row.nunique() == 200
sample[["编号","qa_row","来源","报告年","分层","问","答","answered"]].to_csv(
    out / "抽样索引.csv", index=False, encoding="utf-8-sig")
sheet = sample[["编号","QuestionContent","AnswerContent"]].copy()
for col in ["风险主题","提问性质","回答立场","解释充分性","证据原句"]:
    sheet[col] = ""
sheet.to_csv(out / "试标空表.csv", index=False, encoding="utf-8-sig")
for group, rows in sample.groupby("分层"):
    for _, r in rows.head(2).iterrows():
        print(r.编号,r.QuestionContent,str(r.AnswerContent)[:220])
