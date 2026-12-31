"""
The centering of the saturated cells (detection.maxima_detection.saturation and saturated_size_max of the channel) has
its fields on the cell detection page, each with a check box. Unticking the saturation reads as None, the centering off,
and greys out the size. Unticking the size reads as None, no limit.
"""
import os
from pathlib import Path

import pytest
import yaml

from test_channel_page_writes_no_config import CHANNEL_NAME, _collection, patches  # noqa: F401  (fixture)

from ClearMap.gui.params import CellMapParams

CONFIG = Path(__file__).parents[2] / 'ClearMap' / 'config' / 'defaults' / 'v3.1' / 'cell_map.yml'


def _links(patches):  # noqa: F811
    collection = _collection(CellMapParams, patches, sample_params=None)
    collection.add_channel(CHANNEL_NAME)
    return collection.channel_params[CHANNEL_NAME].params_dict


def test_the_fields_are_the_maxima_detection_settings_of_the_channel(patches):  # noqa: F811
    links = _links(patches)

    assert links['saturation'].keys == ['detection', 'maxima_detection', 'saturation']
    assert links['saturated_size_max'].keys == ['detection', 'maxima_detection', 'saturated_size_max']


def test_a_config_without_the_settings_shows_the_defaults(patches):  # noqa: F811
    links = _links(patches)
    template = yaml.safe_load(CONFIG.read_text())['templates']
    defaults = next(channel['detection']['maxima_detection'] for channel in template.values() if 'detection' in channel)

    for name in ('saturation', 'saturated_size_max'):
        assert links[name].missing_ok
        assert links[name].default == defaults[name]


@pytest.fixture()
def page():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        import ClearMap.gui  # noqa: F401  Chooses the Qt binding (gui/qt_binding) before qtpy is imported
        from qtpy.QtWidgets import QApplication, QWidget
    except Exception as error:  # No Qt binding installed
        pytest.skip(f'No Qt: {error!r}')
    from ClearMap.gui.gui_utils_base import load_ui_into

    app = QApplication.instance() or QApplication([])  # noqa: F841  (kept alive for the widgets)
    widget = QWidget()
    load_ui_into(widget, 'cell_map_params')  # The compound boxes are NumberListBox, promoted in the designer file
    return widget


def test_a_new_page_has_the_centering_off_and_a_limit_ready(page):
    assert page.saturationSinglet.getValue() is None
    assert not page.saturationSpinBox_1.isEnabled()
    assert not page.saturatedSizeMaxSinglet.isEnabled()
    assert page.saturatedSizeMaxSinglet.getValue() == 30


def test_ticking_the_saturation_reads_as_the_maximum_of_a_16_bit_camera(page):
    page.saturationCheckBox.setChecked(True)

    assert page.saturationSpinBox_1.isEnabled() and page.saturatedSizeMaxSinglet.isEnabled()
    assert page.saturationSinglet.getValue() == 65535


@pytest.mark.parametrize('name', ['saturationSinglet', 'saturatedSizeMaxSinglet'])
def test_a_value_shows_ticked_and_unticking_reads_as_none(page, name):
    field = getattr(page, name)

    field.setValue(4095)
    assert field.getValue() == 4095
    field.disableControls()

    assert field.getValue() is None


def test_the_size_keeps_its_value_while_the_centering_is_off(page):
    page.saturationSinglet.setValue(65535)
    page.saturatedSizeMaxSinglet.setValue(50)
    page.saturationSinglet.setValue(None)
    assert not page.saturatedSizeMaxSinglet.isEnabled()
    assert page.saturatedSizeMaxSinglet.getValue() == 50
