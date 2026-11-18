import pytest

from tools.auv_evidence.rendering import text_bounds


@pytest.mark.parametrize('reverse', [False, True])
def test_undrawn_out_of_view_ticks_are_not_clipped_but_real_text_still_is(reverse):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    figure, ax = plt.subplots(figsize=(4, 3), constrained_layout=True)
    ax.plot([0, 3], [0, 1])
    ax.set_xticks([-.5, 0, 1, 2, 3, 3.5], ['OFF_LEFT', '0', '1', '2', '3', 'OFF_RIGHT'])
    ax.set_xlim((3, 0) if reverse else (0, 3))
    result = text_bounds(figure)
    assert not result['text_outside_canvas']
    assert set(result['ignored_off_axis_tick_labels']) >= {'OFF_LEFT', 'OFF_RIGHT'}
    figure.text(1.1, .5, 'REAL_CLIPPED', ha='left')
    assert 'REAL_CLIPPED' in text_bounds(figure)['text_outside_canvas']
    plt.close(figure)
