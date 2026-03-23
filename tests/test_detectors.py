import pytest
from app.detectors import detect_observable_type
from app.models import ObservableType

@pytest.mark.parametrize("observable, expected", [
    ("8.8.8.8", ObservableType.IP),
    ("2001:4860:4860::8888", ObservableType.IP),
    ("google.com", ObservableType.DOMAIN),
    ("44d88612fea8a8f36de82e1278abb02f", ObservableType.HASH),
    ("5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8", ObservableType.HASH),
    ("http://example.com", ObservableType.URL),
    ("invalid@@value", ObservableType.UNKNOWN),
])
def test_detect_observable_type(observable, expected):
    assert detect_observable_type(observable) == expected
