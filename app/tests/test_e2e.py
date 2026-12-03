"""Playwright E2E tests over the real UI served by uvicorn."""

from __future__ import annotations

import os
import socket
import threading
import time

import pytest
import uvicorn

pw = pytest.importorskip("playwright.sync_api")
from playwright.sync_api import expect, sync_playwright  # noqa: E402


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    from xenoblx_app.main import app

    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 30
    while not server.started and time.time() < deadline:
        time.sleep(0.2)
    assert server.started, "uvicorn did not start"
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=10)


@pytest.fixture(scope="session")
def page(base_url):
    os.environ.setdefault("XENOBLX_E2E", "1")
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception as exc:
            pytest.skip(f"chromium unavailable in this environment: {exc}")
        context = browser.new_context()
        context.add_init_script("localStorage.clear();")
        yield context.new_page()
        browser.close()


def test_bench_load_example_and_evaluate(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#btn-load-example")
    total = page.text_content("#total-pct") or ""
    assert "100" in total
    page.click("#btn-evaluate")
    expect(page.locator("#obs-panel .obs").first).to_be_visible(timeout=30000)
    expect(page.locator("#stability-panel .card")).to_be_visible()


def test_bench_add_component_updates_total(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#btn-load-example")
    page.fill("#add-inci", "Glycerin")
    page.fill("#add-pct", "1")
    page.click("#btn-add")
    total = page.text_content("#total-pct") or ""
    assert "101" in total
    rows = page.locator("#components-table tbody tr")
    assert rows.count() == 10


def test_tabs_switch(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#tabs button[data-tab='biblioteca']")
    assert page.locator("#tab-biblioteca").is_visible()
    assert page.locator("#tab-mesa").is_hidden()


def test_library_search(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#tabs button[data-tab='biblioteca']")
    page.fill("#lib-search", "niacinamide")
    page.click("#btn-search")
    expect(page.locator("#lib-results .card").first).to_be_visible(timeout=30000)
    assert "Niacinamide" in (page.text_content("#lib-results") or "")


def test_optimizer_sliders_and_run(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#tabs button[data-tab='otimizador']")
    sliders = page.locator("#weight-sliders input[type=range]")
    assert sliders.count() == 4
    page.click("#btn-load-example")
    page.click("#btn-optimize")
    expect(page.locator("#opt-results .card").first).to_be_visible(timeout=60000)


def test_biosensor_reading(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#tabs button[data-tab='biosensor']")
    page.fill("#bio-rgb", "232,88,138")
    page.click("#btn-bio")
    expect(page.locator("#bio-out .card")).to_be_visible(timeout=30000)
    assert "pH" in (page.text_content("#bio-out") or "")


def test_hair_simulation(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#tabs button[data-tab='hair']")
    page.select_option("#hair-kind", "bleach")
    page.fill("#hair-week", "0")
    page.click("#btn-hair-add")
    page.select_option("#hair-kind", "heat")
    page.fill("#hair-week", "2")
    page.click("#btn-hair-add")
    assert page.locator("#hair-treatments .treat").count() == 2
    page.click("#btn-hair-sim")
    expect(page.locator("#hair-out .card")).to_be_visible(timeout=30000)


def test_theme_toggle_persists(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#theme-toggle")
    theme = page.get_attribute("html", "data-theme")
    assert theme in {"dark", "light"}
    page.reload()
    assert page.get_attribute("html", "data-theme") == theme


def test_report_generation(page, base_url):
    page.goto(f"{base_url}/ui/")
    page.click("#btn-load-example")
    page.click("#btn-report")
    expect(page.locator("#tab-relatorio")).to_be_visible(timeout=30000)
    report = page.text_content("#report-out") or ""
    assert "visto" in report.lower()
