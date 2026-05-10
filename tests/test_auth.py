from prodkit_web_gateway.auth import AuthError, authenticate_local_token, issue_local_token


def test_token_round_trip() -> None:
    token = issue_local_token(
        "developer",
        frozenset({"web:crawl"}),
        secret="secret",
        ttl_seconds=60,
        now=100,
    )

    subject = authenticate_local_token(token, secret="secret", now=120)

    assert subject.subject_id == "developer"
    assert subject.scopes == frozenset({"web:crawl"})


def test_invalid_signature_is_rejected() -> None:
    token = issue_local_token(
        "developer",
        frozenset({"web:crawl"}),
        secret="secret",
        ttl_seconds=60,
    )

    try:
        authenticate_local_token(token, secret="wrong")
    except AuthError as exc:
        assert str(exc) == "invalid_signature"
    else:
        raise AssertionError("invalid signature was accepted")
