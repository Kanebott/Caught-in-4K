"""blender -b --factory-startup --python cli.py -- <tag> [names]: builds cars and renders three views each"""
import faulthandler, sys, os, traceback; faulthandler.enable(open(os.path.join(os.environ["TEMP"], "c4k_fault.txt"), "w")); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run
a = sys.argv[sys.argv.index('--') + 1:]
for f in run.cars.ALL:
    if len(a) > 1 and f.__name__ not in a[1:]: continue
    try:
        o, W = run.build([f.__name__]); run.views(o, W, list(o), a[0])
    except Exception: print('BAD', f.__name__, traceback.format_exc()[-600:])
