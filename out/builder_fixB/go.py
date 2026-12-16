import json,subprocess,sys,shutil
base=json.load(open('shorts/story_01/shots.json'))
fix=json.load(open('shorts/story_01/shots_fix_b.json'))['shots']
m={s['id']:s for s in fix}
base['shots']=[m.get(s['id'],s) for s in base['shots']]
json.dump(base,open('out/builder_fixB/story_01/shots.json','w'))
for sid in sys.argv[1:]:
  for tag,at in ((('a',0.25),('b',0.75)) if not __import__('os').environ.get('ONE') else (('a',0.25),('b',0.75))):
    [__import__('os').remove(x) for x in __import__('glob').glob(f'out/builder_fixB/run/stills/{sid}_*.png')]
    r=subprocess.run([sys.executable,'-m','studio.still','out/builder_fixB/story_01',sid,'--at',str(at),'--out','out/builder_fixB/run','--scale','1.0'],capture_output=True,text=True)
    print(sid,tag,r.stdout[-300:],r.stderr[-300:])
    shutil.copy(__import__('glob').glob(f'out/builder_fixB/run/stills/{sid}_*.png')[0],f'out/builder_fixB/{sid}_{tag}.png')
