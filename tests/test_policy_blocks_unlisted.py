from operator_ops.policy import policy as policy_mod


def test_policy_blocks_unlisted():
    ok, reason = policy_mod.is_allowed_url("https://not-allowlisted.example")
    assert not ok
    assert "allowlist" in reason.lower()
