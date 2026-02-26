import sys

# Attempt to find a Qt binding
try:
    import PyQt6.QtWidgets as QtWidgets
    import PyQt6.QtCore as QtCore
    import PyQt6.QtGui as QtGui
    QT_BINDING = "PyQt6"
    MODULES = [QtWidgets, QtCore, QtGui]
    # Try to add WebEngine
    try:
        import PyQt6.QtWebEngineWidgets as QtWebEngineWidgets
        import PyQt6.QtWebEngineCore as QtWebEngineCore
        import PyQt6.QtWebChannel as QtWebChannel
        MODULES.extend([QtWebEngineWidgets, QtWebEngineCore, QtWebChannel])
    except ImportError:
        print("WARNING: PyQt6 WebEngine/WebChannel not found.")
except ImportError:
    try:
        import PyQt5.QtWidgets as QtWidgets
        import PyQt5.QtCore as QtCore
        import PyQt5.QtGui as QtGui
        QT_BINDING = "PyQt5"
        MODULES = [QtWidgets, QtCore, QtGui]
        try:
            import PyQt5.QtWebEngineWidgets as QtWebEngineWidgets
            import PyQt5.QtWebEngineCore as QtWebEngineCore
            import PyQt5.QtWebChannel as QtWebChannel
            MODULES.extend([QtWebEngineWidgets, QtWebEngineCore, QtWebChannel])
        except ImportError:
            print("WARNING: PyQt5 WebEngine/WebChannel not found.")
    except ImportError:
        try:
            import PySide6.QtWidgets as QtWidgets
            import PySide6.QtCore as QtCore
            import PySide6.QtGui as QtGui
            QT_BINDING = "PySide6"
            MODULES = [QtWidgets, QtCore, QtGui]
            try:
                import PySide6.QtWebEngineWidgets as QtWebEngineWidgets
                import PySide6.QtWebEngineCore as QtWebEngineCore
                import PySide6.QtWebChannel as QtWebChannel
                MODULES.extend([QtWebEngineWidgets, QtWebEngineCore, QtWebChannel])
            except ImportError:
                print("WARNING: PySide6 WebEngine/WebChannel not found.")
        except ImportError:
            try:
                import PySide2.QtWidgets as QtWidgets
                import PySide2.QtCore as QtCore
                import PySide2.QtGui as QtGui
                QT_BINDING = "PySide2"
                MODULES = [QtWidgets, QtCore, QtGui]
                try:
                    import PySide2.QtWebEngineWidgets as QtWebEngineWidgets
                    import PySide2.QtWebEngineCore as QtWebEngineCore
                    import PySide2.QtWebChannel as QtWebChannel
                    MODULES.extend([QtWebEngineWidgets, QtWebEngineCore, QtWebChannel])
                except ImportError:
                    print("WARNING: PySide2 WebEngine/WebChannel not found.")
            except ImportError:
                raise ImportError("No Qt bindings found (PyQt6, PyQt5, PySide6, or PySide2)")

# Expose all classes from the detected binding into the shim's namespace
for module in MODULES:
    for attr in dir(module):
        if not attr.startswith('_'):
            globals()[attr] = getattr(module, attr)

# Ensure Qt orientation and alignment flags are accessible
Qt = QtCore.Qt
QUrl = QtCore.QUrl
QTimer = QtCore.QTimer
QSize = QtCore.QSize
QColor = QtGui.QColor

# Unified Slot and Signal names
if QT_BINDING.startswith("PyQt"):
    Slot = QtCore.pyqtSlot
    Signal = QtCore.pyqtSignal
else:
    Slot = QtCore.Slot
    Signal = QtCore.Signal
