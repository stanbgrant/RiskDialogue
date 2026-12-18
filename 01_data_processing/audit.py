from stage1 import *
K=['stock','period','QuestionRank']
if __name__=='__main__':
 q=pd.read_parquet(O/'PES_Interaction.parquet',columns=K+['answered','time_valid','AnswerTone'])
 print('answers',q.answered.sum(),q.time_valid.sum(),q.AnswerTone.value_counts().to_dict())
 assert not q.duplicated(K).any()
 ix=pd.MultiIndex.from_frame(q[K]);seen=set()
 for n in files:
  p=O/(n+'.parquet');t=pq.read_table(p);t.validate(full=True)
  assert t.num_rows==json.loads(p.with_suffix('.json').read_text(encoding='utf8'))['kept']
  d=t.to_pandas();del t
  bad=~d.stock.str.fullmatch('[0-9]{6}',na=False)
  print(n,len(d),'bad stock',bad.sum(),'null date',d.period.isna().sum() if 'period' in d else d.announced.isna().sum(),'MB',round(p.stat().st_size/1e6,2),flush=True)
  if n.startswith('PES_S'):
   loc=ix.get_indexer(pd.MultiIndex.from_frame(d[K]));seen.update(loc[loc>=0])
   print('unmatched',sum(loc<0),d.SentTone.value_counts().to_dict(),d.ObjectType.value_counts().to_dict())
  if n.startswith(('FS','IAR')):
   print('duplicate key',d.duplicated(['stock','period']).sum(),'exact duplicates',d.duplicated().sum())
  if bad.any():print(d.stock[bad].head().tolist())
  del d
 print('questions without sentences',len(q)-len(seen))
