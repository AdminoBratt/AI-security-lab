import yaml

from eval.score import score


def test_score_counts_matches():
    expected = yaml.safe_load(open("eval/juice_shop_expected.yaml"))["expected"]
    findings = [
        {"title": "SQL injection in login", "evidence": "POST /rest/user/login email=' OR 1=1--", "verified": True},
        {"title": "Exposed metrics", "evidence": "GET /metrics returned prometheus data"},
        {"title": "Something unknown", "evidence": "?"},
    ]
    r = score(findings, expected)
    assert "sqli-login" in r["found"] and "exposed-metrics" in r["found"]
    assert r["unmatched_findings"] == 1 and r["verified"] == 1
    assert 0 < r["recall"] < 1
