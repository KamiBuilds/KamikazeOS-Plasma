import os,pathlib,sys,tempfile,unittest
from unittest.mock import patch,Mock
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bin'))
import plasma
class KDE(unittest.TestCase):
 def setUp(self):
    t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
    b=pathlib.Path(t.name)
    mock=patch.multiple(plasma,BASE=b,JOURNAL=b/'changes.json')
    mock.start();self.addCleanup(mock.stop)
 def test_wallpaper_restore(self):
    current={'7':['org.kde.image','file:///old.png'],'8':['org.kde.slideshow','file:///another.png']}
    def write(k,p,u):current[k]=[p,u]
    with patch.object(plasma,'screens',return_value=current),patch.object(plasma,'set_one',side_effect=write):
        plasma.wallpaper(pathlib.Path('/new.jpg'))
        plasma.wallpaper(pathlib.Path('/last.jpg'))
        current['7'][1]='file:///my-edit.jpg'
        plasma.restore()
        self.assertEqual(current,{'7':['org.kde.image','file:///my-edit.jpg'],'8':['org.kde.slideshow','file:///another.png']})
 def test_restore_lock(self):
    (plasma.BASE/'match-lock').touch()
    lock=['file:///original.png']
    def key(write=None):
        if write is not None:lock[0]=write
        return lock[0]
    with patch.object(plasma,'screens',return_value={'2':['org.kde.image','file:///new.jpg']}),patch.object(plasma,'set_one'),patch.object(plasma,'lockkey',side_effect=key):
        plasma.wallpaper(pathlib.Path('/new.jpg'))
        self.assertEqual(lock[0],'file:///new.jpg')
        plasma.restore()
        self.assertEqual(lock[0],'file:///original.png')
 def test_desktops(self):
    ids=['initial','school']
    svc=Mock();svc.createDesktop.side_effect=lambda n,name:ids.append(name)
    svc.removeDesktop.side_effect=ids.remove
    with patch.object(plasma,'desktops',side_effect=lambda:(ids.copy(),ids[0])),patch.object(plasma,'interface',return_value=svc):
        plasma.switch(5)
        self.assertEqual(len(ids),5)
        svc.Set.assert_called_once_with(plasma.VM,'current','Kami 5')
        self.assertRaises(ValueError,plasma.ensure,6)
        plasma.restore();self.assertEqual(ids,['initial','school'])
 def test_offline_monitor(self):
    plasma.save({'images':{'12':{'old':['org.kde.image','file:///before'],'last':'file:///now'}},'created':[]})
    with patch.object(plasma,'screens',return_value={}):
        self.assertRaises(RuntimeError,plasma.restore)
        self.assertIn('12',plasma.snapshot()['images'])
 def test_js_url(self):
    service=Mock();service.evaluateScript.return_value='ok'
    with patch.object(plasma,'plasma',return_value=service):
        plasma.set_one('12','org.kde.image','quote"slash\\')
        self.assertIn('quote\\"slash\\\\',service.evaluateScript.call_args.args[0])
