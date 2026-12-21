import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'bin'))
import weather,feedback
spec=importlib.util.spec_from_file_location('layout',ROOT/'bin/fetch-layout.py')
layout=importlib.util.module_from_spec(spec)
spec.loader.exec_module(layout)

class Bar(unittest.TestCase):
    def test_sprite(self):
        art='\033[38;2;111;22;33m██\033[0m\n█'
        self.assertEqual(layout.width(art.splitlines()[0]),2)
        stats='System Fedora\nKernel Linux'
        self.assertEqual(layout.layout(art,stats,16).splitlines()[-2:],[*stats.splitlines()])
        self.assertEqual([layout.width(row.split(label)[0]) for row,label in zip(layout.layout(art,stats,120).splitlines(),stats.splitlines())],[6,6])
    def test_weather(self):
        data={'current':dict(time='2026-12-21T11:00',weather_code=2,temperature_2m=4.2,apparent_temperature=1.5,relative_humidity_2m=94,wind_speed_10m=21),
              'daily':dict(time=['2026-12-21'],weather_code=[61],temperature_2m_min=[-2],temperature_2m_max=[5],precipitation_probability_max=[85])}
        with patch.object(weather,'request',return_value=data):
            result=weather.forecast(weather.DEFAULT)
        self.assertEqual(result['summary'],'Partly cloudy')
        self.assertEqual(result['days'][0],dict(day='Today',summary='Rain',low=-2,high=5,rain=85))
    def test_toast(self):
        with patch.object(feedback.theme,'run',return_value=0) as run:
            feedback.toast('Saved')
            self.assertEqual(run.call_args.args[0][-3:],['dashboard','notify','Saved'])
        with patch.object(feedback.theme,'run',return_value=1) as run:
            feedback.toast('Saved')
            self.assertEqual(run.call_args.args[0][:3],['notify-send','-t','2000'])
