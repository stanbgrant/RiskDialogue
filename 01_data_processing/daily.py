from stage1 import *
import hashlib
def daily(year):
 p=D/'daily_panel'/f'year={year}'/'data_0.parquet'
 t=pq.ParquetFile(p).read(columns='Stkcd Trddt Clsprc Dnshrtrd Dnvaltrd Dsmvosd Dsmvtll Dretwd Markettype Trdsta LimitStatus'.split()).to_pandas()
 t.rename(columns={'Stkcd':'stock','Trddt':'trade_date'},inplace=True)
 t.stock=t.stock.astype('string').str.strip().str.zfill(6)
 t.trade_date=pd.to_datetime(t.trade_date).dt.normalize()
 return t
if __name__=='__main__':
 for y in range(2016,2026):
  t=daily(y)
  print(y,len(t),t.duplicated(['stock','trade_date']).sum(),(~t.stock.str.fullmatch('[0-9]{6}')).sum(),t.trade_date.isna().sum(),t.Dretwd.isna().sum(),flush=True)
 for folder in ['公司互动情况表所有','句子基础明细表']:
  with ZipFile(D/(folder+'.zip')) as z:
   for n in z.namelist():
    if n.endswith('.xlsx'):
     a=hashlib.sha256(z.read(n)).hexdigest()
     if (D/folder/n).exists():assert a==hashlib.sha256((D/folder/n).read_bytes()).hexdigest()
     print(n,'SHA256 OK',a,flush=True)

