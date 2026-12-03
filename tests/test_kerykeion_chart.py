from natal_reader.utils.kerykeion_chart_utils import (
    ACTIVE_POINTS,
    UNASPECTED_POINTS,
    build_natal_chart_data,
    get_kerykeion_subject,
)


def _fixture_subject():
    from conftest import FIXTURE_SUBJECT

    bp = FIXTURE_SUBJECT["birthplace"]
    return get_kerykeion_subject(
        FIXTURE_SUBJECT["name"], 1969, 7, 13, 18, 45, bp["place"], bp["country"],
        bp["longitude"], bp["latitude"], bp["timezone"],
    )


def test_wheel_draws_no_aspects_to_unaspected_points():
    # Immanuel 1.9 gives Desc, IC and the south node no aspects, so the text never
    # lists them; the wheel must not draw lines to them either.
    chart_data = build_natal_chart_data(_fixture_subject())

    assert chart_data.aspects
    for aspect in chart_data.aspects:
        assert not {aspect.p1_name, aspect.p2_name} & set(UNASPECTED_POINTS), aspect


def test_unaspected_points_still_drawn_as_glyphs():
    assert set(UNASPECTED_POINTS) <= set(ACTIVE_POINTS)
    chart_data = build_natal_chart_data(_fixture_subject())
    for name in UNASPECTED_POINTS:
        assert getattr(chart_data.subject, name.lower()) is not None
