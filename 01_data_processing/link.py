from stage1 import *
K=['stock','period','QuestionRank']
J=['InstitutionID','period','QuestionRank']
def link():
 q=pd.read_parquet(O/'PES_Interaction.parquet',columns=K+['InstitutionID','QuestionContent','AnswerContent'])
 a=pd.MultiIndex.from_frame(q[K]);b=pd.MultiIndex.from_frame(q[J]);print('ID duplicated',b.duplicated().sum())
 valid=~b.duplicated(keep=False)&q.InstitutionID.notna().to_numpy()
 import numpy as np
 offsets=np.flatnonzero(valid); b=b[valid]
 qa=[None,q.QuestionContent.fillna('').tolist(),q.AnswerContent.fillna('').tolist()]
 seen=set()
 for name in files[1:5]:
  p=O/(name+'.parquet')
  df=pd.read_parquet(p)
  loc=a.get_indexer(pd.MultiIndex.from_frame(df[K]))
  miss=loc<0
  alt=b.get_indexer(pd.MultiIndex.from_frame(df.loc[miss,J]))
  loc[miss]=np.where(alt<0,-1,offsets[alt])
  ok=np.array([i>=0 and bool(s) and s in qa[o][i] for i,s,o in zip(loc,df.Sentence.fillna('').tolist(),df.ObjectType.to_numpy())])
  norm=lambda s:re.sub(r'\s+','',s).rstrip('。！？!?')
  for j in np.flatnonzero((loc>=0)&~ok):
   x=df.Sentence.iat[j]
   if pd.notna(x) and norm(x) and norm(x) in norm(qa[df.ObjectType.iat[j]][loc[j]]):ok[j]=True
  print(name,'no key',(loc<0).sum(),'fallback ok',(miss&ok).sum(),'key not text',((loc>=0)&~ok).sum(),flush=True)
  seen.update(loc[ok])
  df['qa_row']=pd.array(np.where(ok,loc+4,None),dtype='Int32')
  df['match']=np.select([ok&~miss,ok&miss,loc<0],['stock_text','id_text','no_key'],'check_text')
  tmp=p.with_suffix('.tmp')
  df.to_parquet(tmp,index=False,compression='zstd')
  assert pq.ParquetFile(tmp).metadata.num_rows==len(df)
  tmp.replace(p)
  del df
 print('qa without verified link',len(q)-len(seen))
if __name__=='__main__':link()
