"""Offline dashboard smoke tests against the shipped sample and a regression."""
import json
import os
import shutil
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1] / "dashboard"
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for width, theme in [(390, "dark"), (1440, "light")]:
        page = browser.new_page(viewport={"width": width, "height": 1000}, color_scheme=theme)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.route("https://**/*", lambda route: route.abort())
        page.goto((root / "index.html").as_uri())
        page.wait_for_selector("#pace svg", timeout=5000)
        assert page.locator("#pct").inner_text() == "46.8"
        panel = page.locator(".search").inner_text()
        assert "520 → 420 best" in panel and "10 gain / 1k tokens" in panel
        assert "2 attempts" in panel and "1 fresh start" in panel and "target 400" in panel
        assert "Repeated cache size sweeps" in panel
        assert "12 slots" in page.locator("#health").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator("#beamBox").is_hidden()
        page.locator("#t-done").click()
        assert page.locator("#all details").count() == 4
        page.locator("#t-all").click()
        assert page.locator("#all details").count() == 16
        if os.getenv("PREVIEW"):
            page.screenshot(path=f"/tmp/{theme}.png", full_page=True)
        d = json.loads((root / "data.json").read_text())
        old = d["items"]["RB2"]
        item = dict(old, status="blocked", ask="Regression", verified_at=None, verification=None,
                    history=[dict(old, until="2026-03-03T01:19:00Z", reason="Regression")],
                    checks={"1": {"text": "test", "done": False}})
        sample = dict(sha="b"*40, timed=2, skipped=1, last="<img src=x>"+"x"*120,
                      runs=[dict(url="https://github.com/a/b/actions/runs/2", conclusion="failure")])
        d["log"] = [dict(repo=old["repo"], at=old["verified_at"], text="CI elapsed", samples=[sample, sample])]
        d["items"] = {"RB2": item}
        d["campaign"]["beam_runs"] = {
            "a": dict(item="RB2", mode="auto", path="beam", result="verified", seconds=10, used=True),
            "b": dict(item="RB2", mode="auto", path="fallback", result="failed", seconds=20),
            "c": dict(item="RB2", mode="required", path="blocked", result="blocked", seconds=2),
        }
        d["campaign"]["past_audits"] = [{"at": old["verified_at"], "until": item["history"][0]["until"]}]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "board"
            shutil.copytree(root, folder)
            (folder / "data.js").write_text("window.CAMPAIGN_DATA="+json.dumps(d))
            page.goto((folder / "index.html").as_uri())
            page.wait_for_selector("#pace svg", timeout=5000)
        summary = page.locator("#beamSummary").inner_text()
        assert "Auto fallbacks per probe 1/2" in summary and "15.0 s median" in summary
        assert "1/2 (50%) verified" in summary and "1 blocked" in summary
        page.locator("#beamDetails summary").click()
        assert page.locator("#beamRows li").count() == 3
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert "After bbbbbbbbbbbb" in page.locator("#log").inner_text()
        assert "failure" in page.locator("#log").inner_text()
        assert page.locator("#log img").count() == 0
        assert page.locator("#log a").count() == 2
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.locator("#pct").inner_text() == "0.0"
        assert page.locator(".search").count() == 0
        assert "1 reopen" in page.locator("#health").inner_text()
        assert "Reopened" in page.locator("#moves").inner_text()
        assert "V16.0" in page.locator("#pace path.ln").get_attribute("d")
        d.update(json.loads((root.parent / "examples/monorepo.json").read_text()))
        d["campaign"] = dict(mode="monorepo", started_at="2026-03-02T16:00:00Z",
                             as_of="2026-03-03T01:20:00Z")
        d.update(agents={}, usage={}, log=[])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "mono"
            shutil.copytree(root, folder)
            (folder / "data.js").write_text("window.CAMPAIGN_DATA="+json.dumps(d))
            page.goto((folder / "index.html").as_uri())
            page.locator('[data-stream="API"]').click(timeout=5000)
            assert page.locator("#all details").count() == 1
            page.locator("#all details summary").click()
            assert "services/api" in page.locator("#all details").inner_text()
            page.locator("#t-done").click()
            assert page.locator("#all details").count() == 0
            page.locator('.bar button[data-i="P3"]').click()
            assert page.locator("#all details").count() == 5
            assert page.locator('details[data-i="P3"]').get_attribute("open") is not None
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    browser.close()
print("Light desktop, dark mobile, filtering and regression history passed")
