"""blender -b --factory-startup --python shots.py -- out.png yaw name name ... : one row of models"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import render
a = sys.argv[sys.argv.index('--') + 1:]; render.lineup(a[2:], a[0], yaw=float(a[1]), res=(2000, 620), gap=.35)
