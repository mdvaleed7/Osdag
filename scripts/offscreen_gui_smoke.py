"""Optional Linux offscreen validation. This is not a full graphical/CAD acceptance test."""
import contextlib
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def main():
    from OCC.Core.BRepGProp import brepgprop
    from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCC.Core.GProp import GProp_GProps
    from PyQt5.QtCore import QT_VERSION_STR
    from PyQt5.QtWidgets import QApplication

    app = QApplication([])
    props = GProp_GProps()
    brepgprop.VolumeProperties(BRepPrimAPI_MakeBox(2, 3, 4).Shape(), props)
    assert abs(props.Mass() - 24) < 1e-10
    with contextlib.redirect_stdout(sys.stderr):
        from osdag.osdagMainPage import OsdagMainWindow
        from osdag.Common import connectdb
        from osdag.design_type.plate_girder.weldedPlateGirder import PlateGirderWelded
        window = OsdagMainWindow()
        window.resize(900, 600)
        window.show()
        app.processEvents()
        pixmap = window.grab()
    assert window.isVisible() and not pixmap.isNull()
    assert pixmap.width() >= 500 and window.ui.myStackedWidget.count() > 1
    assert all(connectdb(table) for table in ("Bolt", "Material", "Beams"))
    welded = PlateGirderWelded()
    messages = welded.func_for_validation({})
    assert not welded.design_status
    assert any("not assessed" in message for message in messages)
    print(f"Qt {QT_VERSION_STR}: Osdag main window {pixmap.width()}x{pixmap.height()} "
          f"with {window.ui.myStackedWidget.count()} panels; catalogue and welded gate pass; OCC kernel volume {props.Mass():.1f}.")
    window.close()


if __name__ == "__main__":
    main()
