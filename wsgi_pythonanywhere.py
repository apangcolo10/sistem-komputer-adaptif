# Isi berkas WSGI di PythonAnywhere (tab Web > WSGI configuration file) dengan kode berikut.
# Ganti USERNAME dengan username PythonAnywhere kamu.
import sys

path = '/home/USERNAME/sistem-komputer'
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application  # noqa: E402
