# -*- coding: utf-8 -*-
# @Author  : LG

from pathlib import Path

from .image_info_overlay import ImageInfoOverlay


class InfoDockWidget(ImageInfoOverlay):
    """Small, display-only image information in the canvas's top-right corner."""
    def __init__(self, mainwindow):
        super(InfoDockWidget, self).__init__()
        self.mainwindow = mainwindow
        self.update_widget()

    def retranslateUi(self, _form):
        self.update_widget()

    def update_widget(self):
        """Refresh the display without modifying annotation metadata."""
        label = self.mainwindow.current_label
        if label is None:
            self.set_image_info()
        else:
            filename = Path(self.mainwindow.files_list[self.mainwindow.current_index]).name
            self.set_image_info(filename, label.width, label.height)
