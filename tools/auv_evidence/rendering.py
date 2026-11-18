"""Canvas checks for texts that Matplotlib actually draws, including tick limits."""
from __future__ import annotations

import math


def text_bounds(figure):
    import matplotlib.text

    figure.canvas.draw()
    renderer, bounds = figure.canvas.get_renderer(), figure.bbox
    hidden_ticks = set()
    ignored = []
    for axes in figure.axes:
        for axis in (axes.xaxis, axes.yaxis):
            low, high = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                loc = tick.get_loc()
                in_view = (low <= loc <= high or math.isclose(loc, low, rel_tol=1e-10, abs_tol=1e-12)
                           or math.isclose(loc, high, rel_tol=1e-10, abs_tol=1e-12))
                if not tick.get_visible() or not in_view:
                    for label in (tick.label1, tick.label2):
                        hidden_ticks.add(id(label))
                        if label.get_visible() and label.get_text():
                            ignored.append(label.get_text())
    clipped = []
    for obj in figure.findobj(matplotlib.text.Text):
        if id(obj) in hidden_ticks or not obj.get_visible() or not obj.get_text():
            continue
        bb = obj.get_window_extent(renderer)
        if bb.x0 < -2 or bb.y0 < -2 or bb.x1 > bounds.x1+2 or bb.y1 > bounds.y1+2:
            clipped.append(obj.get_text())
    return {'text_outside_canvas': clipped, 'ignored_off_axis_tick_labels': ignored,
            'size_px': [int(bounds.width), int(bounds.height)]}
