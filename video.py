"""Accelith animated line charts (MP4) for social posts.

The main line (gold) draws from left to right with a year and value counter.
An optional second line (muted blue) follows, then the end labels and a
caption fade in. CI colors and fonts from accelith_style.

Formats: "4x5" (1080 x 1350, Instagram and X), "9x16" (1080 x 1920, Reels and
Stories), "16x9" (1920 x 1080). Encoding: H.264, 30 fps, yuv420p, faststart.

Example: charts/growth_10k_since_1950_video.py
"""
import os
import subprocess

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator

from accelith_style import GOLD, MUTED, NAVY, SANS, SERIF, STEEL, WHITE

FPS = 30

# Layout per format: size in px, axes box, y positions of the text lines, font scale.
LAYOUTS = {
    "4x5": dict(size=(1080, 1350), ax=[0.13, 0.20, 0.62, 0.52], brand=0.945,
                title=0.865, title_gap=0.05, sub=0.775, counter=0.11, src=0.035, scale=1.0),
    "9x16": dict(size=(1080, 1920), ax=[0.15, 0.25, 0.58, 0.46], brand=0.95,
                 title=0.88, title_gap=0.042, sub=0.80, counter=0.16, src=0.05, scale=1.15),
    "16x9": dict(size=(1920, 1080), ax=[0.08, 0.17, 0.70, 0.55], brand=0.94,
                 title=0.86, title_gap=0.07, sub=0.75, counter=0.06, src=0.025, scale=0.9),
}


def usd(v):
    """$12.3M, $450K, $950."""
    if abs(v) >= 1e9:
        return f"${v/1e9:.1f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:.1f}M"
    if abs(v) >= 1e3:
        return f"${v/1e3:,.0f}K"
    return f"${v:,.0f}"


def pct(v):
    return f"{v:.1f}%"


def _ease(t):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))


def line_video(main, out, title, subtitle, source, main_label, caption,
               second=None, second_label=None, fmt="4x5", log=False,
               value_format=usd, yticks=None, ylim=None, year_step=None,
               preview=None):
    """Render an animated line chart to MP4.

    main, second: pandas Series with a DatetimeIndex (second is optional).
    title: one or two lines (list of str or str).
    main_label, second_label: end labels, e.g. "$47.0M\\nnominal".
    caption: one sentence that fades in at the end.
    yticks: list of tick values (labels via value_format); ylim: (low, high).
    preview: list of seconds; writes PNG stills next to out instead of the
    video, for a visual check before the full render.
    """
    L = LAYOUTS[fmt]
    W, H = L["size"]
    s = L["scale"]
    titles = [title] if isinstance(title, str) else list(title)

    x = mdates.date2num(main.index.to_pydatetime())
    yv = main.values
    n = len(main)
    if second is not None:
        x2 = mdates.date2num(second.index.to_pydatetime())
        y2 = second.values
    # Timeline in seconds
    t_draw, t_label = (1.0, 9.0), 9.0
    if second is not None:
        t_draw2, t_label2, t_cap, total = (10.5, 12.5), 12.5, 13.3, 16.0
    else:
        t_cap, total = 10.0, 13.0

    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_facecolor(NAVY)
    ax = fig.add_axes(L["ax"])
    ax.set_facecolor(NAVY)
    fig.text(0.07, L["brand"], "A C C E L I T H", fontsize=14 * s, color=MUTED, family=SERIF)
    for i, line in enumerate(titles):
        fig.text(0.07, L["title"] - i * L["title_gap"], line, fontsize=40 * s,
                 color=WHITE, family=SERIF)
    fig.text(0.07, L["sub"], subtitle, fontsize=19 * s, color=MUTED, family=SANS)
    fig.text(0.07, L["src"], source, fontsize=13 * s, color=STEEL, family=SANS)

    if log:
        ax.set_yscale("log")
        ax.minorticks_off()
    if yticks is not None:
        ax.yaxis.set_major_locator(FixedLocator(yticks))
        ax.set_yticklabels([value_format(v).replace(".0", "") for v in yticks])
    else:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: value_format(v).replace(".0", "")))
    if ylim is not None:
        ax.set_ylim(*ylim)
    else:
        lo = min(yv.min(), y2.min()) if second is not None else yv.min()
        hi = max(yv.max(), y2.max()) if second is not None else yv.max()
        pad = (hi - lo) * 0.08
        ax.set_ylim(lo / 1.5 if log else lo - pad, hi * 1.5 if log else hi + pad)
    ax.set_xlim(x[0], x[-1])
    span = main.index[-1].year - main.index[0].year
    step = year_step or (25 if span > 60 else 10 if span > 25 else 5 if span > 10 else 1)
    ax.xaxis.set_major_locator(mdates.YearLocator(step))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(STEEL)
    ax.tick_params(colors=MUTED, labelsize=17 * s, length=0)
    ax.grid(axis="y", color=STEEL, alpha=0.25, lw=0.8)

    gl, = ax.plot([], [], color=GOLD, lw=4)
    gd = ax.scatter([], [], color=GOLD, s=90, zorder=3, clip_on=False)
    glab = ax.annotate("", (x[-1], yv[-1]), xytext=(14, 0), textcoords="offset points",
                       va="center", color=GOLD, fontsize=22 * s, annotation_clip=False)
    if second is not None:
        bl, = ax.plot([], [], color=MUTED, lw=3.5)
        bd = ax.scatter([], [], color=MUTED, s=80, zorder=3, clip_on=False)
        blab = ax.annotate("", (x2[-1], y2[-1]), xytext=(14, 0), textcoords="offset points",
                           va="center", color=MUTED, fontsize=22 * s, annotation_clip=False)
    year_txt = fig.text(0.07, L["counter"], "", fontsize=34 * s, color=WHITE, family=SANS)
    val_txt = fig.text(0.40, L["counter"], "", fontsize=34 * s, color=GOLD, family=SANS)
    cap = fig.text(0.07, L["counter"], "", fontsize=25 * s, color=WHITE, family=SERIF)

    def draw(t):
        a = _ease((t - t_draw[0]) / (t_draw[1] - t_draw[0]))
        k = max(2, int(a * (n - 1)) + 1)
        gl.set_data(x[:k], yv[:k])
        gd.set_offsets([[x[k - 1], yv[k - 1]]])
        if t < t_label + 0.3:
            year_txt.set_text(f"{main.index[k - 1].year}")
            val_txt.set_text(value_format(yv[k - 1]))
        else:
            year_txt.set_text("")
            val_txt.set_text("")
        glab.set_text(main_label if t >= t_label else "")
        if second is not None:
            b = _ease((t - t_draw2[0]) / (t_draw2[1] - t_draw2[0]))
            kb = int(b * (len(y2) - 1)) + 1 if t > t_draw2[0] else 0
            bl.set_data(x2[:kb], y2[:kb])
            bd.set_offsets([[x2[kb - 1], y2[kb - 1]]] if kb >= 1 else np.empty((0, 2)))
            blab.set_text(second_label if t >= t_label2 else "")
        if t >= t_cap:
            cap.set_text(caption)
            cap.set_alpha(min(1.0, (t - t_cap) / 0.6))
        else:
            cap.set_text("")

    def frame(t):
        draw(t)
        fig.canvas.draw()
        return np.asarray(fig.canvas.buffer_rgba())[:, :, :3]

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if preview:
        paths = []
        for t in preview:
            p = f"{out[:-4]}_still_{t:04.1f}.png"
            plt.imsave(p, frame(t))
            paths.append(p)
        plt.close(fig)
        return paths
    tmp = out[:-4] + ".tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
           "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        proc.stdin.write(frame(i / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    os.replace(tmp, out)
    plt.close(fig)
    return out

