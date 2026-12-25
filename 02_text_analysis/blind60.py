"""Create a blinded review sheet once. Never overwrite human work."""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
out = root / 'output/blind60'
out.mkdir(parents=True, exist_ok=True)
data = root / 'data/clean'
keys = ['stock','period']
qa = pd.read_parquet(data/'PES_Interaction.parquet', columns=keys+['meeting_date','QuestionContent','AnswerContent'])
qa['qa_row'] = qa.index + 4
pilot = pd.read_csv(root/'output/pilot01/抽样索引.csv')
blocked = qa[qa.qa_row.isin(pilot.qa_row)].set_index(keys).index
qa = qa[~qa.set_index(keys).index.isin(blocked)]
reports = pd.read_parquet(data/'IAR_Rept.parquet')
r = reports[reports.Reptyp.astype(str).isin(['4','4.0'])]
qa = qa.merge(r[keys+['published']], on=keys, validate='m:1').query('meeting_date >= published')
regex = '亏损|下滑|毛利率|偿债|债务|负债|回款|坏账|应收账款|现金流|资金链|流动性压力'
q,a = [qa[c].str.contains(regex,na=False) for c in ['QuestionContent','AnswerContent']]
groups = []
for i,mask in enumerate([q & a,q & ~a,~q & a,~q & ~a]):
    rows = qa[mask].sample(frac=1,random_state=51+i)
    rows = rows[~rows.set_index(keys).index.isin(blocked)].drop_duplicates(keys).head(15)
    groups.append(rows.assign(stratum=i))
    blocked = blocked.union(rows.set_index(keys).index)
sample = pd.concat(groups).sample(frac=1,random_state=72).reset_index(drop=True)
assert len(sample)==60 and not sample.duplicated(keys).any()
sample['编号'] = sample.index+1
sheet = sample[['编号','QuestionContent','AnswerContent']].copy()
for col in ['问风险','答披露','有缺口']:
    sheet[col]=''
sample[['编号','qa_row','stock','period','stratum']].to_csv(out/'隔离索引.csv',index=False,encoding='utf-8-sig',mode='x')
sheet.to_csv(out/'盲测60.csv',index=False,encoding='utf-8-sig',mode='x')
print(len(sheet))
