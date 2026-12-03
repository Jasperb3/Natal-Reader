import os
import json
from immanuel import charts
from natal_reader.utils.immanuel_natal_chart import CHART_CONFIG
from natal_reader.utils.kerykeion_chart_utils import get_kerykeion_subject, ACTIVE_POINTS
from natal_reader.utils.subject_selection import get_subject_data
from datetime import datetime

subject = get_subject_data()

dob = datetime.strptime(subject["date_of_birth"], "%Y-%m-%d %H:%M:%S")


HOUSE_ATTRS = ["first_house", "second_house", "third_house", "fourth_house", "fifth_house", "sixth_house",
               "seventh_house", "eighth_house", "ninth_house", "tenth_house", "eleventh_house", "twelfth_house"]


def _kerykeion_subject():
    return get_kerykeion_subject(
        subject["name"], dob.year, dob.month, dob.day, dob.hour, dob.minute,
        subject["birthplace"]["place"], subject["birthplace"]["country"],
        subject["birthplace"]["longitude"], subject["birthplace"]["latitude"],
        subject["birthplace"]["timezone"],
    )


def kerykeion_house_placements():
    kerykeion_natal_subject = _kerykeion_subject()
    print("Kerykeion House Placements:")
    for attr in HOUSE_ATTRS:
        house = getattr(kerykeion_natal_subject, attr)
        print(f"  {house.name}: {house.abs_pos:.4f} ({house.sign})")


def kerykeion_planetary_positions():
    kerykeion_natal_subject = _kerykeion_subject()
    print("Kerykeion Planetary Positions:")
    for name in ACTIVE_POINTS:
        point = getattr(kerykeion_natal_subject, name.lower())
        print(f"  {name}: {point.abs_pos:.4f} ({point.sign}, {point.house})")


def immanuel_house_placements():
    immanuel_natal_subject = charts.Subject(dob, subject["birthplace"]["latitude"], subject["birthplace"]["longitude"])
    immanuel_subject_natal = charts.Natal(immanuel_natal_subject, config=CHART_CONFIG)
    immanuel_houses_data = immanuel_subject_natal.houses

    for house in immanuel_houses_data.values():
        print(house)


def immanuel_planetary_positions():
    immanuel_natal_subject = charts.Subject(dob, subject["birthplace"]["latitude"], subject["birthplace"]["longitude"])
    immanuel_subject_natal = charts.Natal(immanuel_natal_subject, config=CHART_CONFIG)
    immanuel_planetary_positions_data = immanuel_subject_natal.objects

    for planet in immanuel_planetary_positions_data.values():
        print(planet)


def run_tests():
    # kerykeion_house_placements()
    kerykeion_planetary_positions()
    # immanuel_house_placements()
    immanuel_planetary_positions()


if __name__ == "__main__":
    run_tests()



