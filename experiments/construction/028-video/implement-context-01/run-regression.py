from pathlib import Path
import subprocess,os,json,datetime,hashlib,shutil,xml.etree.ElementTree as ET,sys
mode=sys.argv[1]
choices={'affected-01':['-q','-Dtest=StreamForwarderTest#unauthorizedUpstreamStaleEpochAndDuplicateProduceNoFanout','test'],'class-01':['-q','-Dtest=StreamForwarderTest','test'],'regression-01':['clean','verify']}
root=Path('experiments/construction/028-video/implement-context-01')/mode;root.mkdir()
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,data): (root/name).write_text(json.dumps(data,indent=2)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
env=os.environ.copy();env['JAVA_HOME']='/usr/lib/jvm/java-21-openjdk-amd64';env['PATH']=env['JAVA_HOME']+'/bin:'+env['PATH']
files=sorted(Path('Projeto/src').rglob('*.java'))+[Path('Projeto/pom.xml')]
inputs={'recorded_at':now(),'source_POM_sha256':{str(p):sha(p) for p in files},'HEAD':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'JAVA_HOME':env['JAVA_HOME']}
save('inputs.json',inputs)
for command,name in [(['java','-version'],'java-version.txt'),(['mvn','-version'],'maven-version.txt')]:
 (root/name).write_bytes(subprocess.check_output(command,env=env,stderr=subprocess.STDOUT))
cmd=['mvn','-f','Projeto/pom.xml']+choices[mode];start=now()
with (root/'maven.log').open('wb') as log: completed=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
execution={'started_at':start,'finished_at':now(),'command':cmd,'JAVA_HOME':env['JAVA_HOME'],'exit':completed.returncode};save('execution.json',execution)
reports=root/'surefire-reports';reports.mkdir();totals=dict(tests=0,failures=0,errors=0,skipped=0)
for f in Path('Projeto/target/surefire-reports').glob('TEST-*.xml'):
 if mode!='regression-01' and not f.name.endswith('.StreamForwarderTest.xml'):continue
 shutil.copy2(f,reports/f.name)
 r=ET.parse(f).getroot()
 for k in totals: totals[k]+=int(r.attrib[k])
result={**execution,'stage':'Implement','status':'PASS' if completed.returncode==0 else 'FAIL','totals':totals,'XML_files':len(list(reports.glob('*.xml'))),'source_POM_count':len(files),'Test_stage_started':False}
if mode=='regression-01':
 result.update(baseline_tests=1686,new_tests=totals['tests']-1686,added_this_correction=3)
 jar=Path('Projeto/target/ott-streaming-1.0-SNAPSHOT.jar')
 if completed.returncode==0:
  assert all(totals[k]==0 for k in ['failures','errors','skipped']) and jar.is_file()
  shutil.copy2(jar,root/jar.name);result['JAR']={'path':str(root/jar.name),'sha256':sha(jar),'bytes':jar.stat().st_size};(root/'SHA256SUMS').write_text(sha(jar)+'  '+jar.name+'\n')
 else: result['JAR']='Not published from failed build'
result['sources_unchanged_during_build']=all(sha(Path(p))==h for p,h in inputs['source_POM_sha256'].items());assert result['sources_unchanged_during_build']
save('result.json',result)
restored=[]
for name in subprocess.check_output(['git','ls-files','Projeto/target'],text=True).splitlines():
 p=Path(name);original=subprocess.check_output(['git','show','HEAD:'+name])
 if p.exists() and p.read_bytes()!=original:
  dest=root/'tracked-target-generated'/p.relative_to('Projeto/target');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
  p.write_bytes(original);restored.append(name)
save('tracked-build-restoration.json',{'restored_only_generated_tracked_target':restored})
print(json.dumps(result,indent=2))
raise SystemExit(completed.returncode)
