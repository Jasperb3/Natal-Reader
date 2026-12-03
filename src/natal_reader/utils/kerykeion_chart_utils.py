import os
from kerykeion import AstrologicalSubjectFactory, AstrologicalSubjectModel, ChartDataFactory, ChartDataModel, ChartDrawer
from natal_reader.utils.screenshot_util import capture_svg_screenshot

# Points drawn on the wheel. Passed to both the subject (kerykeion 6 omits Mean
# Lilith and the south node from its default subject points) and the chart data.
ACTIVE_POINTS = [
    "Sun",
    "Moon",
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune",
    "Pluto",
    "True_North_Lunar_Node",
    "Chiron",
    "Ascendant",
    "Medium_Coeli",
    "Descendant",
    "Imum_Coeli",
    "Mean_Lilith",
    "True_South_Lunar_Node",
]

# Matched to immanuel_natal_chart.py's aspect set/orbs (CHART_CONFIG.aspects and
# Immanuel's default planet orbs) as closely as Kerykeion's API allows: same six
# aspect types, same major-aspect orbs. Kerykeion's own default swaps quincunx
# for quintile, which would have drawn wheel lines the report text never
# mentions and omitted ones it does (P1-6). Residual difference: Immanuel's
# per-planet orb table varies by planet speed; Kerykeion's orb is a single flat
# value per aspect type.
ACTIVE_ASPECTS = [
    {"name": "conjunction", "orb": 10},
    {"name": "opposition", "orb": 10},
    {"name": "square", "orb": 10},
    {"name": "trine", "orb": 10},
    {"name": "sextile", "orb": 6},
    {"name": "quincunx", "orb": 3},
]
AXIS_ORB_LIMIT = 1

# Immanuel 1.9's default unaspected_objects: the chart text lists no aspects to
# these, so the wheel draws none either. Their glyphs stay on the wheel.
UNASPECTED_POINTS = ["Descendant", "Imum_Coeli", "True_South_Lunar_Node"]


def get_kerykeion_subject(name: str, year: int, month: int, day: int, hour: int, minute: int, city: str, nation: str, longitude: float, latitude: float, timezone: str) -> AstrologicalSubjectModel:
    subject = AstrologicalSubjectFactory.from_birth_data(
        name,
        year,
        month,
        day,
        hour,
        minute,
        city=city,
        nation=nation,
        lng=longitude,
        lat=latitude,
        tz_str=timezone,
        online=False,
        active_points=ACTIVE_POINTS,
        houses_system_identifier="P"  # Placidus — matches immanuel_natal_chart.py's CHART_CONFIG.house_system
    )

    return subject



def build_natal_chart_data(subject: AstrologicalSubjectModel) -> ChartDataModel:
    chart_data = ChartDataFactory.create_natal_chart_data(
        subject,
        active_points=ACTIVE_POINTS,
        active_aspects=ACTIVE_ASPECTS,
        # kerykeion 6.1 widens Sun/Moon orbs by 1.5° in natal charts unless this
        # is set; keep flat orbs so the wheel matches ACTIVE_ASPECTS exactly.
        point_orb_adjustments={},
        # kerykeion 4 hid aspects to Asc/MC/Desc/IC with orb >= 1° (its hidden
        # `axes_orbit: 1` setting); 6.x applies no axis limit unless this is set.
        axis_orb_limit=AXIS_ORB_LIMIT,
    )
    aspects = [a for a in chart_data.aspects if not {a.p1_name, a.p2_name} & set(UNASPECTED_POINTS)]
    return chart_data.model_copy(update={"aspects": aspects})


def get_kerykeion_natal_chart(subject: AstrologicalSubjectModel, output_directory: str) -> str:
    chart_data = build_natal_chart_data(subject)
    # style="classic" keeps the pre-v6 wheel look (6.x defaults to "modern").
    natal_chart = ChartDrawer(chart_data, style="classic")

    print(f"Natal chart = {natal_chart}")

    svg_name = f"{subject.name.replace(' ', '')}NatalChart"
    natal_chart.save_svg(output_path=output_directory, filename=svg_name)
    svg_renamed_path = f"{output_directory}/{svg_name}.svg"
    png_file_path = capture_svg_screenshot(svg_renamed_path, output_directory)
    final_png_file_path = f"{output_directory}/{subject.name.replace(' ', '')}NatalChart.png"
    os.rename(png_file_path, final_png_file_path)
    print(f"Natal chart saved to {final_png_file_path}")
    return final_png_file_path


if __name__ == "__main__":
    test_dir = "tests"
    subject = get_kerykeion_subject("John Doe", 1990, 1, 1, 0, 0, "New York", "United States", -74.006, 40.7128, "America/New_York")
    get_kerykeion_natal_chart(subject, test_dir)

