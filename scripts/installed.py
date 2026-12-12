"""Use existing SSH routes to inspect extension handler signatures. Only identifiers leave the host."""

import asyncio
import json
import shlex

from fleet.transport import LOCAL, collect, fleet

CODE = r"""
import ast,glob,os,re,json,sys
base=sys.argv[1]+'/klippy/extras'
modules={}
for file in glob.glob(base+'/*.py')+glob.glob(base+'/mmu/*.py')+glob.glob(base+'/mmu/*/*.py')+glob.glob(base+'/AFC/*.py'):
    label=os.path.relpath(file,base)
    if not (os.path.islink(file) or re.match(r'(?:afc|mmu|cartographer|eddy|probe|timelapse|spoolman|klippain|shaketune)',label,re.I)):continue
    try:
        tree=ast.parse(open(file,'rb').read())
    except (OSError,SyntaxError):continue
    handlers={}
    commands={}
    for cls in ast.walk(tree):
        if not isinstance(cls,ast.ClassDef):continue
        cmd=next((getattr(a.value,"s",None) for a in cls.body if isinstance(a,ast.Assign) and getattr(a.targets[0],"id",None)=="CMD"),None)
        if isinstance(cmd,str):
            for fn in cls.body:
                if isinstance(fn,ast.FunctionDef) and fn.name=="_run":commands[fn]=cmd
    for fn in ast.walk(tree):
        if not isinstance(fn,ast.FunctionDef) or not (fn.name.startswith("cmd_") or fn in commands):continue
        fields={}
        for x in ast.walk(fn):
            if isinstance(x,ast.Call) and getattr(x.func,'attr','').startswith('get') and getattr(x.func.value,'id','')=='gcmd' and x.args:
                key=getattr(x.args[0],'s',None)
                if isinstance(key,str) and re.match(r'^[A-Z_0-9]+$',key):
                    value="required or dynamic"
                    if len(x.args)>1:
                        value="expression"
                        try:
                            v=ast.literal_eval(x.args[1])
                            if isinstance(v,(int,float,bool)) or v is None:value=v
                        except (ValueError,TypeError):pass
                    fields[key]=value
        handlers[commands.get(fn,fn.name[4:].upper())]=fields
    modules[label]=handlers
endpoints={}
base=os.path.expanduser(sys.argv[2])+"/moonraker/components"
for file in glob.glob(base+"/*.py")+glob.glob(base+"/*/*.py"):
    label=os.path.relpath(file,base).split("/")[0].replace(".py","")
    if label not in sys.argv[3:]:continue
    try:tree=ast.parse(open(file,"rb").read())
    except (OSError,SyntaxError):continue
    for call in ast.walk(tree):
        if not isinstance(call,ast.Call) or getattr(call.func,"attr","")!="register_endpoint" or len(call.args)<2:continue
        path=getattr(call.args[0],"s",None)
        if not isinstance(path,str) or not path.startswith("/"):continue
        if "WEBSOCKET" in [getattr(k,"attr","") for k in list(call.args[3:])+[v.value for v in call.keywords]]:continue
        verbs={getattr(x,"attr",getattr(x,"s","")) for x in ast.walk(call.args[1])}
        for method in ("GET","POST","DELETE"):
            if method in verbs or "all" in verbs:endpoints[method+" "+path]=label
print(json.dumps([modules,list(endpoints.items())]))
"""


async def inspect(p):
    path = (await p.request("/printer/info"))["klipper_path"]
    args = [
        path,
        p.profile.get("moonraker_dir", "~/moonraker"),
        *(await p.request("/server/info"))["components"],
    ]
    res = await p.ssh("nice -n 15 python3 -B -c " + shlex.quote(CODE) + " " + shlex.join(args), timeout=60)
    if res["exit_code"]:
        raise ValueError("extension source unavailable")
    mods, api = json.loads(res["stdout"])
    (LOCAL / (p.name + ".routes.json")).write_text(json.dumps(dict(api)))
    return {
        cmd: {
            "module": label,
            "source": "inferred from installed handler",
            "names": sorted(fields),
            "inferred_defaults": fields,
        }
        for label, handlers in mods.items()
        for cmd, fields in handlers.items()
    }


async def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    try:
        result = await collect(
            {n: inspect(p) for n, p in (await fleet.load()).items() if p.profile.get("ssh")}
        )
        print({n: v.get("error", len(v)) for n, v in result.items()})
        for n, v in result.items():
            if "error" not in v:
                (LOCAL / (n + ".handlers.json")).write_text(json.dumps(v))
    finally:
        await fleet.close()


if __name__ == "__main__":
    asyncio.run(main())
