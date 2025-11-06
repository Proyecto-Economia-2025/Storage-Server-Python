import sys
print("Python executable:", sys.executable)
print("Python path:")
for path in sys.path:
    print(" ", path)
    
try:
    import flask
    print("Flask imported successfully!")
    print("Flask location:", flask.__file__)
except ImportError as e:
    print("Error importing Flask:", e)