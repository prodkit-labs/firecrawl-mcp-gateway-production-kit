from prodkit_web_gateway.policy import BoundaryError, require_allowed_url


def test_allowed_fixture_url() -> None:
    page = require_allowed_url("https://example.com/docs/gateway-safety")

    assert page.title == "Gateway Safety Fixture"


def test_arbitrary_url_is_denied() -> None:
    try:
        require_allowed_url("https://unreviewed.example/private")
    except BoundaryError as exc:
        assert str(exc) == "url_not_allowed"
    else:
        raise AssertionError("unreviewed url was accepted")
