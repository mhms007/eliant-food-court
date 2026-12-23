# Paste this into the WSGI configuration file on PythonAnywhere
# (Web tab -> "WSGI configuration file" link). Replace YOURUSERNAME.
import sys

project_home = "/home/YOURUSERNAME/eliant-food-court"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from run import app as application  # noqa: E402,F401
