#!/usr/bin/env python3
"""Plasma wallpaper and private Kitty palette."""
import json, os, pathlib, re, subprocess, sys, tempfile
BASE=pathlib.Path(os.environ.get("XDG_CONFIG_HOME",str(pathlib.Path.home()/".config")))/"kamikaze-plasma"
KEYS=("accent","bg","panel","surface","border","fg","muted","on")
def read_json(p,default):
    try:return json.loads(p.read_text())
    except (OSError,ValueError):return default
def atomic(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,"w") as f:f.write(data)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def run(args):
    try: return subprocess.run(args,timeout=3,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
    except (OSError,subprocess.SubprocessError):return 1
def presets():return read_json(BASE/"themes.json",{})
def image_for(theme):
    path=BASE/"wallpapers"/theme["wallpaper"]
    if path.is_file():return path.resolve()
    return BASE/"wallpaper.png"
def state():
    themes=presets(); active=read_json(BASE/"theme-state.json",{}).get("id","midnight")
    if active not in themes:active="midnight"
    chosen=themes[active]
    custom=read_json(BASE/"theme-state.json",{}).get("custom","")
    if custom=="../wallpaper.png":chosen={**chosen,"wallpaper":custom}
    elif custom and pathlib.Path(custom).name==custom and (BASE/"wallpapers"/custom).is_file():chosen={**chosen,"wallpaper":custom}
    return {"id":active,**chosen,"path":str(image_for(chosen)), "available":[{"id":k,"label":v["label"],"accent":v["accent"],"ready":(BASE/"wallpapers"/v["wallpaper"]).is_file()} for k,v in themes.items()]}
def apply(id,wall=None):
    all_themes=presets()
    if id not in all_themes:raise ValueError("Unknown theme")
    t=all_themes[id]
    if not all(re.fullmatch(r"#[0-9a-fA-F]{6}",t[k]) for k in KEYS):raise ValueError("Invalid palette")
    # Keep the user's default Kitty config untouched; only modify the private theme.
    p=BASE/"kitty/kitty.conf"
    text=p.read_text()
    for k,v in {"background":t["bg"],"foreground":t["fg"],"selection_background":t["surface"],"selection_foreground":t["fg"],"cursor":t["accent"],"color0":t["panel"],"color4":t["accent"],"color6":t["accent"],"color7":t["fg"],"color8":t["muted"],"color12":t["accent"],"color14":t["accent"],"color15":t["fg"]}.items():
        text=re.sub(r"(?m)^"+k+r"\s+.*$",k+" "+v,text)
    image=wall if wall and wall.is_file() else image_for(t)
    relative=image.resolve().relative_to(BASE.resolve())
    if not re.fullmatch(r"(wallpapers/[-a-zA-Z0-9_]+[.]jpg|wallpaper[.]png)",str(relative)):
        raise ValueError("Unexpected wallpaper path")
    if (BASE/".kami-plasma2").is_file() and "KDE" in os.environ.get("XDG_CURRENT_DESKTOP","").split(":"):
        import plasma
        plasma.wallpaper(image)
    atomic(p,text)
    atomic(BASE/"theme-state.json",json.dumps({"id":id,"custom":wall.name if wall and wall.parent==BASE/"wallpapers" else "../wallpaper.png" if wall else ""})+"\n")
    if image.name.startswith("custom-"):
        index=BASE/"carousel.json"
        prefs=read_json(index,{})
        prefs[image.name]=id
        atomic(index,json.dumps(prefs))
    return state()
if __name__=="__main__":
    cmd=sys.argv[1] if len(sys.argv)>1 else "state"
    if cmd=="state":print(json.dumps(state()))
    elif cmd=="restore":print(json.dumps(apply(state()["id"],pathlib.Path(state()["path"]) if read_json(BASE/"theme-state.json",{}).get("custom") else None)))
    elif cmd=="apply" and len(sys.argv)==3:print(json.dumps(apply(sys.argv[2])))
    else:raise SystemExit("theme.py state | restore | apply ID")
