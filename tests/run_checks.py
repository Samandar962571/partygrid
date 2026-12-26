"""Execute the retained standalone regressions with an isolated environment.

The pytest wrapper imports this module. It also works as a plain Python runner
when pytest cannot be installed. All legacy assertions execute in subprocesses;
nothing starts a server or writes artifacts merely because pytest collects it.
"""
import argparse
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
CHECKS=Path(__file__).resolve().parent/'checks'
PYTHON_CHECKS=tuple(sorted(p.name for p in CHECKS.glob('test_*.py')))
HTTP_CHECKS=frozenset(('test_http.py','test_online.py','test_tv.py','test_v3.py','test_v5.py','test_v6.py','test_v7.py'))
CANVAS_CHECKS=('test_main_v7.js','test_render_v7.js')

def env_for(artifacts):
    env=dict(os.environ)
    pythonpath=[str(ROOT/'src')]
    if env.get('PYTHONPATH'):pythonpath.append(env['PYTHONPATH'])
    env.update(PYTHONPATH=os.pathsep.join(pythonpath),
               PARTYGRID_TEST_ARTIFACTS=str(artifacts),PYTHONUNBUFFERED='1',
               PYTHONHASHSEED='0')
    # These tests only contact local loopback servers and require no account.
    for name in ('NO_PROXY','no_proxy'):
        old=env.get(name,'')
        env[name]=','.join(filter(None,(old,'localhost','127.0.0.1')))
    env.pop('PYTHONOPTIMIZE',None)
    env.pop('PARTYGRID_DB_PATH',None)
    env['PARTYGRID_WEB_ROOT']=str(ROOT/'web')
    return env

def execute(command,artifacts,timeout=120):
    """Return output on success, or fail with the full script transcript."""
    kwargs={'cwd':ROOT,'env':env_for(artifacts),'stdout':subprocess.PIPE,
            'stderr':subprocess.STDOUT,'text':True,'encoding':'utf-8','errors':'replace'}
    if os.name=='posix':kwargs['start_new_session']=True
    elif os.name=='nt':kwargs['creationflags']=subprocess.CREATE_NEW_PROCESS_GROUP
    proc=subprocess.Popen(command,**kwargs)
    try:output,_=proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        if os.name=='posix':
            try:os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError:pass
        else:proc.kill()
        output,_=proc.communicate()
        raise AssertionError(f'Check timed out ({timeout}s): {command}\n{output}') from exc
    if proc.returncode:
        raise AssertionError(f'Check failed ({proc.returncode}): {command}\n{output}')
    return output

def python_check(name,artifacts):
    if name not in PYTHON_CHECKS:raise ValueError('Unknown Python check: '+str(name))
    return execute([sys.executable,str(CHECKS/name)],artifacts)

def canvas_available():
    node=shutil.which('node')
    if not node:return False
    probe=subprocess.run([node,'-e',"require('@napi-rs/canvas').createCanvas(1,1)"],
                         cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
    return probe.returncode==0

def canvas_check(artifacts):
    if not canvas_available():raise RuntimeError('Run npm ci to install the native Canvas dev dependency.')
    logs=[execute([sys.executable,str(CHECKS/'generate_test_states.py')],artifacts)]
    for script in CANVAS_CHECKS:
        logs.append(execute([shutil.which('node'),str(CHECKS/script)],artifacts))
    return ''.join(logs)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canvas',action='store_true',help='Run only native Canvas/VM render checks')
    parser.add_argument('--only',choices=PYTHON_CHECKS,help='Run a single Python regression')
    args=parser.parse_args()
    try:
        if args.canvas:
            with tempfile.TemporaryDirectory(prefix='partygrid-canvas-') as artifacts:
                print(canvas_check(artifacts),end='')
            return 0
        names=(args.only,) if args.only else PYTHON_CHECKS
        count=0;failed=[]
        for name in names:
            if name=='test_online.py' and importlib.util.find_spec('aiohttp') is None:
                print('SKIP',name,'(install requirements.txt)');continue
            with tempfile.TemporaryDirectory(prefix='partygrid-regression-') as artifacts:
                try:
                    transcript=python_check(name,artifacts)
                    print(transcript,end='')
                    print('PASS',name);count+=1
                except AssertionError as exc:
                    print('FAIL',name,exc,file=sys.stderr);failed.append(name)
        print(f'{count} standalone checks passed; {len(failed)} failed.')
        return int(bool(failed))
    except (RuntimeError,AssertionError) as exc:
        print(exc,file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
