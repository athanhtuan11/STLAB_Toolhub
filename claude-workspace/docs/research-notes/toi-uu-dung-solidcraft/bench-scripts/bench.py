import subprocess,time,json,sys,os
CLI=r"C:\Program Files\SolidCraft\solidcraft-cli.exe"
def busy():
    o=subprocess.run(['tasklist','/FI','IMAGENAME eq solidcraft-cli.exe'],capture_output=True,text=True).stdout
    return 'solidcraft-cli.exe' in o
def run(script,extra,tag):
    while busy(): time.sleep(2)
    out=f"t-{tag}.json"
    t=time.perf_counter()
    r=subprocess.run([CLI,'run',script,'--timings','--json-out',out,'--quiet']+extra,capture_output=True,text=True)
    w=time.perf_counter()-t
    tot=None
    try:
        d=json.load(open(out)); tot=d.get('total_ms'); ms=[x['ms'] for x in d['timings']]
    except Exception as e: ms=[]
    print(f"{tag:32s} rc={r.returncode} wall={w:7.2f}s total_ms={tot} last_op_ms={ms[-1] if ms else None:} ", r.stderr[-200:].strip() if r.returncode else '', flush=True)
    return w,ms
for spec in sys.argv[1:]:
    script,tag,*extra=spec.split('|')
    run(script,[a for a in extra if a],tag)
