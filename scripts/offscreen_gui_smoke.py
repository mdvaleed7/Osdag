"""Optional Linux offscreen validation. This is not a full graphical/CAD acceptance test."""
import argparse
import contextlib
import importlib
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


def check_import_order(first):
    from PyQt5.QtWidgets import QApplication
    app = QApplication([])
    with contextlib.redirect_stdout(sys.stderr):
        importlib.import_module(first)
        from osdag.Common import connectdb, KEY_DP_FAB_SHOP
        from osdag.utils.common.component import Beam, Bolt
        from osdag.utils.common.is800_2007 import IS800_2007
    assert app is not None and connectdb("Bolt")
    assert Beam.__name__ == "Beam" and Bolt.__name__ == "Bolt"
    assert KEY_DP_FAB_SHOP in IS800_2007.cl_5_4_1_Table_5["gamma_mf"]
    print(f"Independent first import passed: {first}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-import", choices=["osdag.utils.common.is800_2007", "osdag.Common",
                                                   "osdag.utils.common.component", "osdag.gui.ui_template"])
    args = parser.parse_args()
    if args.first_import:
        check_import_order(args.first_import)
    else:
        main()
