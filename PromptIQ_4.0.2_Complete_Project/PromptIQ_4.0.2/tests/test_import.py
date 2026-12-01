import promptiq as pi


def test_import_and_version():
    assert pi.__version__ == "4.0.2"
    assert callable(pi.ask)
