from app.validators import validate_observable, validate_bulk

def test_validate_observable():
    assert validate_observable("8.8.8.8")[0] is True
    assert validate_observable("")[0] is False
    assert validate_observable("not-an-observable")[0] is False

def test_validate_bulk():
    inputs = ["8.8.8.8", "8.8.8.8 ", "google.com", "", "invalid"]
    results = validate_bulk(inputs)
    
    assert len(results) == 4  # Empty string skipped
    assert results[0][1] is True  # 8.8.8.8
    assert results[1][2] == "Duplicate value"  # Second 8.8.8.8
    assert results[2][1] is True  # google.com
    assert results[3][1] is False # invalid
