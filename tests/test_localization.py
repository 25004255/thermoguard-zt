import json
from pathlib import Path


def test_languages():
    en, vi = (
        json.loads(Path(f"web/i18n/{lang}.json").read_text(encoding="utf-8"))
        for lang in ("en", "vi")
    )
    assert en.keys() == vi.keys()
    assert all(v.strip() for v in vi.values())
    assert en["demo"] != vi["demo"]
    for filename in [
        "assets/vendor/chart.umd.js",
        "assets/fonts/vi.woff2",
        "assets/fonts/latin.woff2",
    ]:
        assert (Path("web") / filename).stat().st_size > 10000
