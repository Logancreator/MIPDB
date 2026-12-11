"""Plot leaf-count predictions before and after fine-tuning."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from scipy import stats
from sklearn.metrics import mean_absolute_error, mean_squared_error


INPUT_FILE = Path(__file__).with_name("SI-2.xlsx")
OUTPUT_FILE = Path(__file__).with_name("regression_before_after_finetune.png")

FIG_SIZE = (12.0, 5.8)
OUTPUT_DPI = 600
RANDOM_SEED = 42

TRUE_COLUMN = "True Values"
PREDICTED_COLUMN = "Predicted Values"
STAGE_COLUMN = "Stage"
CLASS_COLUMN = "Class"
NAME_COLUMN = "Name"

CLASS_ORDER = ("ZeroShot", "FineTune")
CLASS_TITLES = {
    "ZeroShot": "Before fine-tuning (zero-shot)",
    "FineTune": "After fine-tuning",
}
STAGE_LABELS = {"v3-v5": "V3–V5", "v6-vt": "V6–VT"}
STAGE_COLORS = {"v3-v5": "#2878B5", "v6-vt": "#E07A2D"}

FONT_LABEL = 11
FONT_TITLE = 13
FONT_TICK = 9
FONT_STATS = 8.5


def load_data(path: Path) -> pd.DataFrame:
    """Load predictions and verify that both conditions contain the same images."""
    data = pd.read_excel(path)
    required = (
        TRUE_COLUMN,
        PREDICTED_COLUMN,
        STAGE_COLUMN,
        CLASS_COLUMN,
        NAME_COLUMN,
    )
    missing = set(required).difference(data.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    data = data[list(required)].copy()
    if data.isna().any().any():
        raise ValueError("The input contains missing values in required columns.")

    for column in (TRUE_COLUMN, PREDICTED_COLUMN):
        data[column] = pd.to_numeric(data[column], errors="raise")
    if not np.isfinite(data[[TRUE_COLUMN, PREDICTED_COLUMN]].to_numpy()).all():
        raise ValueError("True and predicted values must be finite numbers.")

    data[CLASS_COLUMN] = data[CLASS_COLUMN].astype(str)
    data[STAGE_COLUMN] = data[STAGE_COLUMN].astype(str).str.lower()
    data[NAME_COLUMN] = data[NAME_COLUMN].astype(str)

    classes = set(data[CLASS_COLUMN])
    if classes != set(CLASS_ORDER):
        raise ValueError(
            f"Expected exactly {CLASS_ORDER} in {CLASS_COLUMN}, found {sorted(classes)}."
        )
    if data.duplicated([NAME_COLUMN, CLASS_COLUMN]).any():
        raise ValueError("Each image must appear only once in each fine-tuning condition.")

    paired = data.pivot(index=NAME_COLUMN, columns=CLASS_COLUMN)
    if paired.isna().any().any():
        raise ValueError("Every image must have both before- and after-fine-tuning rows.")
    for column in (TRUE_COLUMN, STAGE_COLUMN):
        before = paired[column][CLASS_ORDER[0]]
        after = paired[column][CLASS_ORDER[1]]
        if not before.equals(after):
            raise ValueError(
                f"Each image must have matching {column} values before and after fine-tuning."
            )

    unknown_stages = set(data[STAGE_COLUMN]).difference(STAGE_LABELS)
    if unknown_stages:
        raise ValueError(f"Unknown growth stages: {sorted(unknown_stages)}")
    return data


def confidence_band(
    x: np.ndarray,
    y: np.ndarray,
    x_range: np.ndarray,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Return a 95% confidence band for the fitted mean response."""
    if len(x) < 3 or np.ptp(x) == 0:
        return None

    slope, intercept, *_ = stats.linregress(x, y)
    degrees_of_freedom = len(x) - 2
    residuals = y - (slope * x + intercept)
    residual_error = np.sqrt(np.sum(residuals**2) / degrees_of_freedom)
    x_mean = np.mean(x)
    sum_squared_deviations = np.sum((x - x_mean) ** 2)
    t_value = stats.t.ppf(0.975, degrees_of_freedom)
    margin = t_value * residual_error * np.sqrt(
        1 / len(x) + (x_range - x_mean) ** 2 / sum_squared_deviations
    )
    fitted = slope * x_range + intercept
    return fitted - margin, fitted + margin


def draw_stage(
    ax: plt.Axes,
    group: pd.DataFrame,
    stage: str,
    jitter: dict[str, float],
    stats_index: int,
) -> None:
    """Draw one growth stage and report fit and prediction-error statistics."""
    x = group[TRUE_COLUMN].to_numpy(dtype=float)
    y = group[PREDICTED_COLUMN].to_numpy(dtype=float)
    x_plot = np.array(
        [value + jitter[name] for value, name in zip(x, group[NAME_COLUMN])]
    )
    color = STAGE_COLORS[stage]

    ax.scatter(
        x_plot,
        y,
        s=44,
        color=color,
        alpha=0.76,
        edgecolors="white",
        linewidths=0.5,
        zorder=3,
    )

    if len(x) >= 2 and np.ptp(x) > 0:
        slope, intercept, r_value, _, _ = stats.linregress(x, y)
        x_range = np.linspace(x.min(), x.max(), 100)
        fitted = slope * x_range + intercept
        ax.plot(x_range, fitted, color=color, linewidth=1.8, zorder=4)

        band = confidence_band(x, y, x_range)
        if band is not None:
            ax.fill_between(
                x_range,
                band[0],
                band[1],
                color=color,
                alpha=0.13,
                linewidth=0,
                zorder=2,
            )
        r_squared = r_value**2
    else:
        r_squared = float("nan")

    rmse = np.sqrt(mean_squared_error(x, y))
    mae = mean_absolute_error(x, y)
    stats_text = (
        f"{STAGE_LABELS[stage]} (n={len(x)})\n"
        f"Linear-fit R² = {r_squared:.3f}\n"
        f"RMSE = {rmse:.3f} leaves\n"
        f"MAE = {mae:.3f} leaves"
    )
    ax.text(
        0.035,
        0.965 - stats_index * 0.22,
        stats_text,
        transform=ax.transAxes,
        fontsize=FONT_STATS,
        color=color,
        va="top",
        linespacing=1.25,
        bbox={
            "boxstyle": "round,pad=0.4",
            "facecolor": "white",
            "edgecolor": color,
            "alpha": 0.9,
            "linewidth": 0.8,
        },
        zorder=5,
    )


def create_plot(data: pd.DataFrame) -> plt.Figure:
    """Create paired panels for zero-shot and fine-tuned predictions."""
    plt.rcParams["axes.unicode_minus"] = False
    fig, axes = plt.subplots(1, 2, figsize=FIG_SIZE, sharex=True, sharey=True)

    names = sorted(data[NAME_COLUMN].unique())
    random_state = np.random.default_rng(RANDOM_SEED)
    jitter = {name: float(random_state.uniform(-0.06, 0.06)) for name in names}

    all_values = data[[TRUE_COLUMN, PREDICTED_COLUMN]].to_numpy(dtype=float)
    axis_min = 0.0
    axis_max = float(np.ceil(all_values.max() + 0.75))
    axis_range = np.array([axis_min, axis_max])

    for ax, class_name in zip(axes, CLASS_ORDER):
        condition = data[data[CLASS_COLUMN] == class_name]
        for stats_index, stage in enumerate(STAGE_LABELS):
            group = condition[condition[STAGE_COLUMN] == stage]
            draw_stage(ax, group, stage, jitter, stats_index)

        ax.plot(
            axis_range,
            axis_range,
            color="#333333",
            linestyle=(0, (4, 3)),
            linewidth=1.2,
            alpha=0.8,
            zorder=1,
        )
        ax.set_xlim(axis_min, axis_max)
        ax.set_ylim(axis_min, axis_max)
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(CLASS_TITLES[class_name], fontsize=FONT_TITLE, fontweight="bold")
        ax.set_xlabel("Measured leaf count", fontsize=FONT_LABEL, labelpad=7)
        ax.tick_params(
            axis="both",
            which="major",
            labelsize=FONT_TICK,
            width=0.9,
            length=4,
            direction="out",
        )
        ax.grid(
            True,
            linestyle=":",
            linewidth=0.8,
            color="#8c8c8c",
            alpha=0.35,
            zorder=0,
        )
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_linewidth(0.9)
            spine.set_color("#444444")

    axes[0].set_ylabel("Predicted leaf count", fontsize=FONT_LABEL, labelpad=8)
    stage_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            linestyle="",
            markerfacecolor=STAGE_COLORS[stage],
            markeredgecolor="white",
            markersize=8,
            label=STAGE_LABELS[stage],
        )
        for stage in STAGE_LABELS
    ]
    stage_handles.extend(
        [
            Line2D([0], [0], color="#333333", linestyle=(0, (4, 3)), label="1:1 line"),
            Line2D([0], [0], color="#555555", linewidth=1.8, label="Linear fit"),
        ]
    )
    fig.legend(
        handles=stage_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.045),
        ncol=4,
        frameon=False,
        fontsize=FONT_TICK,
    )
    fig.suptitle(
        "Leaf-count predictions before and after fine-tuning",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.012,
        "The same images are shown in both panels. Horizontal jitter is for visibility only.",
        ha="center",
        fontsize=8,
        color="#555555",
    )
    fig.tight_layout(rect=(0.02, 0.12, 0.98, 0.93), w_pad=1.8)
    return fig


def main() -> None:
    """Load the paired evaluation table and save the comparison figure."""
    data = load_data(INPUT_FILE)
    figure = create_plot(data)
    figure.savefig(OUTPUT_FILE, dpi=OUTPUT_DPI, bbox_inches="tight")
    plt.close(figure)
    print(f"Saved figure to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
