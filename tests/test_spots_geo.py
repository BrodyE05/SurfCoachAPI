from app.spots.geo import haversine_miles


def test_same_point_is_zero():
    assert haversine_miles(33.19, -117.39, 33.19, -117.39) == 0


def test_oceanside_to_la_jolla_shores():
    # Roughly 30 miles apart in a straight line.
    miles = haversine_miles(33.1959, -117.3795, 32.86083, -117.25694)
    assert 22 < miles < 28


def test_distance_is_symmetric():
    a = haversine_miles(33.0, -117.0, 34.0, -118.0)
    b = haversine_miles(34.0, -118.0, 33.0, -117.0)
    assert abs(a - b) < 1e-9
