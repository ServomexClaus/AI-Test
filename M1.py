from pathlib import Path

import numpy as np
from bokeh.io import output_file, save
from bokeh.layouts import column, row
from bokeh.models import Button, ColumnDataSource, CustomJS, LinearColorMapper, Slider
from bokeh.palettes import Turbo256
from bokeh.plotting import figure


def mandelbrot(width: int, height: int, center_x: float, center_y: float, scale: float, max_iter: int) -> np.ndarray:
    x_min = center_x - scale / 2.0
    x_max = center_x + scale / 2.0
    y_span = scale * (height / width)
    y_min = center_y - y_span / 2.0
    y_max = center_y + y_span / 2.0

    x = np.linspace(x_min, x_max, width)
    y = np.linspace(y_min, y_max, height)
    c = x[None, :] + 1j * y[:, None]

    z = np.zeros_like(c)
    image = np.zeros(c.shape, dtype=np.float64)
    mask = np.ones(c.shape, dtype=bool)

    for i in range(max_iter):
        z[mask] = z[mask] * z[mask] + c[mask]
        escaped = np.greater(np.abs(z), 2.0, where=mask, out=np.zeros_like(mask))
        image[escaped & mask] = i + 1
        mask &= ~escaped
        if not mask.any():
            break

    image[mask] = max_iter
    return image


def build_app() -> None:
    width = 600
    height = 420
    center_x = -0.75
    center_y = 0.0
    scale = 3.0
    max_iter = 120

    img = mandelbrot(width, height, center_x, center_y, scale, max_iter)
    y_span = scale * (height / width)
    x_min = center_x - scale / 2.0
    y_min = center_y - y_span / 2.0

    source = ColumnDataSource(
        data={
            "image": [img.tolist()],
            "x": [x_min],
            "y": [y_min],
            "dw": [scale],
            "dh": [y_span],
        }
    )

    mapper = LinearColorMapper(palette=Turbo256, low=0, high=max_iter)
    plot = figure(
        title="M1: Interactive Mandelbrot",
        width=900,
        height=620,
        tools="pan,wheel_zoom,box_zoom,reset,save",
        active_scroll="wheel_zoom",
        x_range=(x_min, x_min + scale),
        y_range=(y_min, y_min + y_span),
    )
    plot.image(image="image", x="x", y="y", dw="dw", dh="dh", color_mapper=mapper, source=source)
    plot.xaxis.axis_label = "Real"
    plot.yaxis.axis_label = "Imaginary"

    sx = Slider(title="Center X", start=-2.5, end=1.5, value=center_x, step=0.01)
    sy = Slider(title="Center Y", start=-1.5, end=1.5, value=center_y, step=0.01)
    ss = Slider(title="Scale", start=0.2, end=4.0, value=scale, step=0.01)
    sm = Slider(title="Max Iterations", start=20, end=400, value=max_iter, step=1)
    reset_btn = Button(label="Reset View", button_type="primary")

    callback = CustomJS(
        args=dict(source=source, plot=plot, sx=sx, sy=sy, ss=ss, sm=sm, mapper=mapper),
        code="""
const width = 600;
const height = 420;
const cx = sx.value;
const cy = sy.value;
const scale = ss.value;
const maxIter = Math.floor(sm.value);

const ySpan = scale * (height / width);
const xMin = cx - scale / 2.0;
const xMax = cx + scale / 2.0;
const yMin = cy - ySpan / 2.0;
const yMax = cy + ySpan / 2.0;

const image = [];
for (let py = 0; py < height; py++) {
    const row = new Array(width);
    const y0 = yMin + (py / (height - 1)) * (yMax - yMin);
    for (let px = 0; px < width; px++) {
        const x0 = xMin + (px / (width - 1)) * (xMax - xMin);
        let x = 0.0;
        let y = 0.0;
        let iter = 0;
        while ((x * x + y * y <= 4.0) && (iter < maxIter)) {
            const xTemp = x * x - y * y + x0;
            y = 2.0 * x * y + y0;
            x = xTemp;
            iter += 1;
        }
        row[px] = iter;
    }
    image.push(row);
}

source.data = {
    image: [image],
    x: [xMin],
    y: [yMin],
    dw: [scale],
    dh: [ySpan],
};

plot.x_range.start = xMin;
plot.x_range.end = xMax;
plot.y_range.start = yMin;
plot.y_range.end = yMax;
mapper.high = maxIter;
source.change.emit();
""",
    )

    for slider in (sx, sy, ss, sm):
        slider.js_on_change("value", callback)

    reset_btn.js_on_click(
        CustomJS(
            args=dict(sx=sx, sy=sy, ss=ss, sm=sm),
            code="""
sx.value = -0.75;
sy.value = 0.0;
ss.value = 3.0;
sm.value = 120;
""",
        )
    )

    controls = column(sx, sy, ss, sm, reset_btn, width=280)
    layout = row(controls, plot)

    output_path = Path("M1.html").resolve()
    output_file(output_path, title="M1 Interactive Mandelbrot")
    save(layout)
    print(f"Created: {output_path}")


if __name__ == "__main__":
    build_app()
