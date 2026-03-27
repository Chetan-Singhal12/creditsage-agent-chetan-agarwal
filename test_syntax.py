import py_compile
import sys

files = ['data_logic.py', 'agent_manager.py', 'start.py', 'run.py']
errors = 0
for f in files:
    try:
        py_compile.compile(f, doraise=True)
        print(f"Syntax OK: {f}")
    except Exception as e:
        print(f"Syntax ERROR in {f}:\n{e}")
        errors += 1

sys.exit(errors)
