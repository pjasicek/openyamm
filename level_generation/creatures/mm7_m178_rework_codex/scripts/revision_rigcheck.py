from revision_common import *
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
gg.quaternion=lambda mats:np.roll(R.from_matrix(mats).as_quat(),1,axis=-1)
cfg=json.loads((V/'parent-gate-config.json').read_text());rg=gg.Glb(Path(sys.argv[1]));report=gg.Report(cfg)
for clip,a,start,end in rg.clips():
    t=np.arange(start,end+.00001,1/48)
    if len(t)<3:continue
    gg.bone_gates(rg,rg.pose(a,t),t,clip,cfg,report,[])
save(W/'rigcheck.json',[x for x in report.rows.values() if x['status']=='FAIL'])
