from pathlib import Path
from zipfile import ZipFile
from concurrent.futures import ProcessPoolExecutor
import io,re,html,json,os
import pandas as pd,pyarrow as pa,pyarrow.parquet as pq
D=Path(__file__).resolve().parents[1]/'data'; O=D/'clean';O.mkdir(parents=True,exist_ok=True)
files=['PES_Interaction']+['PES_SentenceBasDetail'+i for i in ['','1','2','3']]+['FS_Comscfd','FS_Combas','FS_Comins','IAR_Rept','STK_Violation_Main']
def source(name):
 p=D/(name+'.xlsx')
 if p.exists():return p
 for f in D.glob('*.zip'):
  with ZipFile(f) as z:
   if p.name in z.namelist():return io.BytesIO(z.read(p.name))
 raise FileNotFoundError(name)
def rows(z):
 with z.open('xl/worksheets/sheet1.xml') as fh:
  pending=b''
  while block:=fh.read(2**20):
   parts=(pending+block).split(b'</row>');pending=parts.pop()
   for b in parts:yield b[b.index(b'<c '):]
def clean(name):
 out=O/(name+'.parquet')
 if out.exists() and out.with_suffix('.json').exists():return
 z=ZipFile(source(name));r=rows(z)
 pat=re.compile(rb'<c [^>]*>(?:(?:<is><t[^>]*>|<v>)([^<]*)(?:</t></is>|</v>))?</c>')
 def parse(b):
  v=pat.findall(b)
  if len(v)!=b.count(b'<c '):raise ValueError((name,b[:250]))
  return [html.unescape(x.decode()).strip() or None for x in v]
 h=parse(next(r));labels=parse(next(r));units=parse(next(r))
 meta=dict(zip(h,labels));n=0;writer=None;batch=[];saved=0
 def flush():
  nonlocal writer,saved
  df=pd.DataFrame(batch,columns=h);batch.clear()
  df.rename(columns={'Symbol':'stock','Stkcd':'stock','Accper':'period','EndDate':'period','ReportDate':'meeting_date','Annodt':'published','DeclareDate':'correction_dates' if name=='FS_Comscfd' else 'announced','DisposalDate':'disposal'},inplace=True)
  df['stock']=df.stock.str.replace(r'^(\d+)\.0$',r'\1',regex=True).str.zfill(6)
  if name.startswith('FS_'):df=df.loc[df.Typrep.eq('A')].copy()
  if name=='FS_Comscfd':df=df[['stock','period','IfCorrect','correction_dates','C001000000','C002000000','C003000000','C001001000','C005000000']]
  if name=='IAR_Rept':df=df[['stock','period','published','Reptyp','Sctcd']]
  if df.empty:return
  for k in df:
   if k in ['period','meeting_date','published','announced','disposal','QuestionTime','AnswerTime']:
    fmt='%Y-%m-%d' + (' %H:%M:%S' if k.endswith('Time') else '')
    raw=df[k];df[k]=pd.to_datetime(raw,format=fmt,errors='coerce')
    if (raw.notna()&df[k].isna()).any():print(name,k,'invalid',raw[df[k].isna()].dropna().head(2).tolist(),flush=True)
   elif re.fullmatch('[ABC][0-9]{9}',k) or k in ['SumPenalty','Penalty']:df[k]=pd.to_numeric(df[k],errors='raise').astype(float)
   elif k in ['QuestionRank','Source','BriefingTimes','AnswerWordNum','ObjectType','Reptyp','Sctcd','IfCorrect'] or k.startswith('IsInc'):df[k]=pd.to_numeric(df[k].replace({'Y':'1','N':'0'})).astype('Int32')
   else:df[k]=df[k].astype('string')
  if name=='PES_Interaction':
   df['answered']=df.AnswerContent.notna()
   df.loc[~df.answered,'AnswerTone']=pd.NA
   df['time_valid']=df.answered & (df.AnswerTime>=df.QuestionTime)
  table=pa.Table.from_pandas(df,preserve_index=False)
  if writer is None:writer=pq.ParquetWriter(out,table.schema,compression='zstd')
  writer.write_table(table);saved+=len(df)
 for b in r:
  v=parse(b);n+=1
  if len(v)!=len(h):raise ValueError((name,n,len(v),len(h)))
  batch.append(v)
  if len(batch)>=40000:flush()
 if batch:flush()
 writer.close()
 assert pq.ParquetFile(out).metadata.num_rows==saved
 out.with_suffix('.json').write_text(json.dumps(dict(source=n,kept=saved,fields=meta),ensure_ascii=False,indent=2),encoding='utf8')
 print(name,n,saved,flush=True)
if __name__=='__main__':
 import sys
 with ProcessPoolExecutor(5) as pool:
  jobs=[pool.submit(clean,n) for n in (sys.argv[1:] or files)]
  for j in jobs:
   j.result()




