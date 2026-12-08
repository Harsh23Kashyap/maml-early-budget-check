"""Start the upstream train_maml_system.py with the fork start method.

macOS defaults to spawn, which re-imports the unguarded upstream entry script inside each
ProcessPoolExecutor worker and kills the pool. Fork avoids the re-import without editing upstream code.
"""
import multiprocessing
import os
import runpy
import sys

if __name__ == "__main__":
    multiprocessing.set_start_method("fork")
    script = sys.argv[1]
    sys.argv = [script] + sys.argv[2:]
    sys.path.insert(0, os.path.dirname(script))
    runpy.run_path(script, run_name="__main__")
