import pathlib,sys,sqlite3,json,os,datetime
from pathlib import Path
P=Path;proj=P.cwd();rid=os.environ['CODEX_THREAD_ID'];c=sqlite3.connect((P.home()/'.codex/state_5.sqlite').as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
root=c.execute('select * from threads where id=?',(rid,)).fetchone(); skill,agent,idx,verdict,positive=sys.argv[1:];idx=int(idx);name='/root/'+agent
r=c.execute("select * from threads where agent_path=? and json_extract(source,'$.subagent.thread_spawn.parent_thread_id')=?",(name,rid)).fetchone(); assert r
calls=[]
for l in P(root['rollout_path']).open(encoding='utf8'):
 d=json.loads(l);v=d.get('payload',{});
 if v.get('type')=='function_call' and v.get('name','') in ('spawn_agent','followup_task'):
  a=json.loads(v['arguments']);
  if a.get('task_name',a.get('target','')).split('/')[-1]==agent:calls.append((d['timestamp'],v['name'],a))
returns=[]
for l in P(r['rollout_path']).open(encoding='utf8'):
 d=json.loads(l);v=d.get('payload',{});
 if v.get('type')=='task_complete' and v.get('last_agent_message'):returns.append((d['timestamp'],v))
target=P('.aris/traces')/skill/'2026-12-01_run01';target.mkdir(parents=True,exist_ok=True);t,tool,a=calls[idx-1];end,out=returns[idx-1];m=dict(skill=skill,run_id='harness-evolution-20261201',executor='codex',executor_model=root['model'],executor_family='openai',reviewer_backend='codex',project_dir=str(proj));dump=lambda path,x:path.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8');dump(target/'run.meta.json',m);meta=dict(**m,call_number=idx,purpose=f'{agent}-{idx}',agent_id=r['id'],agent_path=name,turn_id=out['turn_id'],tool=tool,backend='codex',requested_reviewer_model=calls[0][2]['model'],reported_reviewer_model=r['model'],reviewer_model=r['model'],reviewer_model_source='Codex host threads.model matched on parent thread and agent_path',reasoning_effort=r['reasoning_effort'],requested_effort=calls[0][2]['reasoning_effort'],completion_source='host task_complete',review_independence='same-family',review_completed=True,review_scope_complete=True,review_positive=positive=='yes',acceptance_status='provisional' if positive=='yes' else 'none',verdict=verdict,started_at=t,completed_at=end,cwd=r['cwd']);prefix=f'{idx:03}-{agent}';dump(target/(prefix+'.request.json'),dict(**meta,prompt=a['message']));dump(target/(prefix+'.meta.json'),meta);(target/(prefix+'.response.md')).write_text(out['last_agent_message'],encoding='utf8');print(r['id'],r['model'],r['reasoning_effort'],out['turn_id']);
