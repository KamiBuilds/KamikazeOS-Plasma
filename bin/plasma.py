"""KDE Plasma 6 session bridge. All changes are user scoped."""
import json,os,sys,subprocess,pathlib,time
from theme import BASE,atomic,read_json
JOURNAL=BASE/'plasma-changes.json'
VM='org.kde.KWin.VirtualDesktopManager'
def interface(service,path,name):
    import dbus
    return dbus.Interface(dbus.SessionBus().get_object(service,path),name)
def plasma():
    return interface('org.kde.plasmashell','/PlasmaShell','org.kde.PlasmaShell')
def props():
    return interface('org.kde.KWin','/VirtualDesktopManager','org.freedesktop.DBus.Properties')
def snapshot():
    return read_json(JOURNAL,{'images':{},'created':[]})
def save(s):
    atomic(JOURNAL,json.dumps(s))
def desktops():
    d=props().GetAll(VM)
    ids=[str(x[1]) for x in sorted(d['desktops'])]
    return ids,str(d['current'])
def active():
    ids,current=desktops()
    return {'active':ids.index(current)+1 if current in ids else 0,'count':len(ids)}
def ensure(n):
    if not 1<=n<=5:raise ValueError('Choose desktop 1–5')
    ids,_=desktops()
    while len(ids)<n:
        interface('org.kde.KWin','/VirtualDesktopManager',VM).createDesktop(len(ids),'Kami '+str(len(ids)+1))
        after,_=desktops()
        if after[:-1]!=ids:raise RuntimeError('KWin desktop list changed')
        s=snapshot();s['created'].append(after[-1]);save(s);ids=after
    return ids[n-1]
def switch(n):
    props().Set(VM,'current',ensure(n))
def screens():
    code="""var a=[]; desktops().forEach(function(d){
      if(d.screen<0)return;
      d.currentConfigGroup=['Wallpaper','org.kde.image','General'];
      a.push([d.id,d.wallpaperPlugin,d.readConfig('Image','')]);
    });print(JSON.stringify(a));"""
    entries=json.loads(str(plasma().evaluateScript(code)).strip())
    return {str(int(k)):[plugin,path] for k,plugin,path in entries}
def set_one(k,plugin,value):
    code="""var d=desktopById(%d);
    if(d){
      d.wallpaperPlugin='org.kde.image';
      d.currentConfigGroup=['Wallpaper','org.kde.image','General'];
      d.writeConfig('Image',%s);
      d.wallpaperPlugin=%s;print('ok');
    }"""%(int(k),json.dumps(value),json.dumps(plugin))
    if str(plasma().evaluateScript(code)).strip()!='ok':raise RuntimeError('Plasma did not accept the wallpaper')
def same(a,b):
    return str(a).removeprefix('file://')==str(b).removeprefix('file://')
def lockkey(write=None):
    cmd=['kwriteconfig6' if write is not None else 'kreadconfig6','--file','kscreenlockerrc','--group','Greeter','--group','Wallpaper','--group','org.kde.image','--group','General','--key','Image']
    if write is not None:cmd.extend([write] if write else ['--delete'])
    return subprocess.check_output(cmd,text=True).strip()
def wallpaper(p):
    old=screens()
    if not old:raise RuntimeError('No active Plasma desktops')
    s=snapshot();url=p.resolve().as_uri()
    for k,(plugin,value) in old.items():
        rec=s['images'].get(k)
        if not rec or plugin!='org.kde.image' or not same(value,rec['last']):
            rec={'old':[plugin,value]}
        rec['last']=url;s['images'][k]=rec;save(s)
        set_one(k,'org.kde.image',url)
    if (BASE/'match-lock').exists():
        current=lockkey()
        if 'lock' not in s or not same(s['lock']['last'],current):s['lock']={'old':current}
        s['lock']['last']=url;save(s);lockkey(url)
def unlock_setting(s):
    if 'lock' in s:
        if same(lockkey(),s['lock']['last']):lockkey(s['lock']['old'])
        del s['lock'];save(s)
def restore():
    s=snapshot()
    if s['images']:
        current=screens()
        for k,r in list(s['images'].items()):
            if k not in current:continue
            plugin,value=current[k]
            if plugin=='org.kde.image' and same(value,r['last']):set_one(k,*r['old'])
            del s['images'][k];save(s)
    unlock_setting(s)
    for k in reversed(s['created'][:]):
        ids,_=desktops()
        if k in ids and len(ids)>1:
            interface('org.kde.KWin','/VirtualDesktopManager',VM).removeDesktop(k)
            if k in desktops()[0]:raise RuntimeError('KWin retained a desktop')
        s['created'].remove(k);save(s)
    if s['images']:raise RuntimeError('Reconnect original displays and retry restore before removing the installation.')
PANEL_STATE=BASE/'panel-visibility.json'

def panel_modes():
    script="""var out={}; panels().forEach(function(p){
      if(p.location=="bottom" || p.location=="top")
        out[String(p.id)]=p.hiding;
    });print(JSON.stringify(out));"""
    return json.loads(str(plasma().evaluateScript(script)).strip())

def set_mode(pid,mode):
    script="""var p=panelById(%d);if(p){p.hiding=%s;print(p.hiding);}"""%(int(pid),json.dumps(mode))
    if str(plasma().evaluateScript(script)).strip()!=mode:
        raise RuntimeError('Plasma rejected panel visibility')

def single_bar():
    saved=read_json(PANEL_STATE,{})
    for pid,mode in panel_modes().items():
        if mode not in ('none','dodgewindows','windowsgobelow'):continue
        saved[pid]=mode
        atomic(PANEL_STATE,json.dumps(saved))
        set_mode(pid,'autohide')

def restore_panels():
    if not PANEL_STATE.exists():return
    saved=json.loads(PANEL_STATE.read_text())
    current=panel_modes()
    for pid,mode in list(saved.items()):
        if pid not in current:continue
        if current[pid]=='autohide':set_mode(pid,mode)
        del saved[pid]
        atomic(PANEL_STATE,json.dumps(saved))
    if saved:raise RuntimeError('Reconnect displays before restoring panel visibility')
    PANEL_STATE.unlink(missing_ok=True)

def main(args):
    op=args[0]
    if op=='doctor':
        print('KWin desktops',active())
        monitors=screens()
        if not monitors:raise RuntimeError('No active Plasma desktops')
        print('Wallpaper interfaces accessible for',len(monitors),'desktop(s)')
    elif op=='single':single_bar()
    elif op=='panels':restore_panels()
    elif op=='state':print(json.dumps(active()))
    elif op=='switch':switch(int(args[1]))
    elif op=='five':ensure(5)
    elif op=='restore':restore()
    elif op=='match-lock':
        flag=BASE/'match-lock'
        if args[1]=='on':flag.touch()
        elif args[1]=='off':flag.unlink(missing_ok=True);unlock_setting(snapshot())
        else:raise ValueError('Choose on or off')
    else:raise ValueError(op)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except Exception as e:
        if sys.argv[1:]==['state']:print('{"active":0,"count":0}')
        else:print('KDE bridge:',e,file=sys.stderr);sys.exit(1)
