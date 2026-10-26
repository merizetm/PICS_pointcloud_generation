import bpy
import subprocess, sys

py_exec = sys.executable #bpy.app.binary_path_python
print(py_exec)

subprocess.call([str(py_exec), '-m', 'ensurepip', '--user'])
subprocess.call([str(py_exec), '-m', 'pip', 'install', '--upgrade', 'pip'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/jinja2-3.1.4-py3-none-any.whl']) #Jinja2-3.0.2-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/MarkupSafe-2.1.1-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/h5py-3.6.0-cp310-cp310-manylinux_2_12_x86_64.manylinux2010_x86_64.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/laspy-2.5.4-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/werkzeug-3.0.6-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/itsdangerous-2.2.0-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/click-8.1.7-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/blinker-1.6.3-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/flask-3.0.3-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/six-1.10.0-py2.py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/tenacity-6.3.1-py2.py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/plotly-5.1.0-py2.py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/dash_core_components-2.0.0-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/dash_table-5.0.0-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/dash_html_components-2.0.0-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/dash-2.18.1-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/open3d-0.18.0-cp310-cp310-manylinux_2_27_x86_64.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/pascal_voc_writer-0.1.4-py2.py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/pypng-0.0.21-py3-none-any.whl'])
#subprocess.call([str(py_exec), '-m', 'pip', 'install', '--user', 'whl/PyYAML-6.0.2-cp310-cp310-manylinux_2_17_x86_64.manylinux2014_x86_64.whl'])

bpy.ops.preferences.addon_install(overwrite = True, filepath='range_scanner.zip')
bpy.ops.preferences.addon_enable(module='range_scanner')