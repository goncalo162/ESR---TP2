from pathlib import Path
import hashlib, json, os, shutil, subprocess, xml.etree.ElementTree as ET
base=Path('experiments/construction/036-overlay/test-01'); suites=base/'controlled-runs';suites.mkdir(exist_ok=True)
run=suites/('run-%02d'%(len(list(suites.glob('run-*')))+1));run.mkdir();classes=run/'classes';classes.mkdir()
m=json.loads((base/'fixed-artifact.json').read_text());j=Path(m['JAR']['path']);assert hashlib.sha256(j.read_bytes()).hexdigest()==m['JAR']['sha256']
xml=Path(m['regression']).parent/'surefire-reports/TEST-pt.uminho.esr.ott.overlay.OverlayRecoveryTest.xml'
cp=ET.parse(xml).find("properties/property[@name='java.class.path']").get('value').split(os.pathsep)
dependencies=[p for p in cp if p.endswith('.jar')];assert all(Path(p).is_file() for p in dependencies)
source_base=Path(m['archived_sources']); source_hashes=json.loads((base/'source-POM-sha256.json').read_text())
fixtures=[source_base/('Projeto/src/test/java/pt/uminho/esr/ott/overlay/'+n+'.java') for n in ('NeighborManagerTest','NeighborDiscoveryTest','OverlayRecoveryTest','CandidateCacheTest')]
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==source_hashes[str(p.relative_to(source_base))] for p in fixtures)
helper=base/'controlled-tools/V035Controlled.java';shutil.copyfile(helper,run/'V035Controlled.java.input')
java=Path('/usr/lib/jvm/java-21-openjdk-amd64/bin');classpath=os.pathsep.join([str(j),*dependencies]); commands=[[str(java/'javac'),'--release','21','-cp',classpath,'-d',str(classes),str(helper),*map(str,fixtures)], [str(java/'java'),'-cp',os.pathsep.join([classpath,str(classes)]),'pt.uminho.esr.ott.overlay.V035Controlled']]
statuses=[]
for cmd,name in zip(commands,['compile.log','controlled.log']):
 with (run/name).open('x') as out:
  status=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT).returncode
 statuses.append(status)
 if status:break
(run/'result.json').write_text(json.dumps({'commands':commands,'exits':statuses,'jar_sha256':m['JAR']['sha256'],'kind':'controlled clock, serial owner, resolver, writer and transport fixtures','passed':statuses==[0,0],'passed_oracles':(run/'controlled.log').read_text().splitlines() if (run/'controlled.log').exists() else []},indent=2)+'\n')
print(run, statuses);raise SystemExit(statuses[-1])
