"""Smoke tests for the dashboard routes: upload, results and chart pages."""

import io
from pathlib import Path

import pytest

from src.app.app import CHART_PAGES, app

SAMPLE = Path(__file__).resolve().parents[1] / "sample_projects" / "low_risk" / "calculator.py"


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def post_file(client, content, name):
    return client.post(
        "/analyze",
        data={"project": (io.BytesIO(content), name)},
        content_type="multipart/form-data",
    )


def results_url(client):
    """Upload the sample file and return the URL of its results page."""
    response = post_file(client, SAMPLE.read_bytes(), "calculator.py")
    return response.headers["Location"]


# --- landing, upload form, assets ---

def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"/upload" in response.data


def test_upload_page_has_the_form(client):
    response = client.get("/upload")
    assert response.status_code == 200
    assert b"<form" in response.data


def test_plotly_js_is_served(client):
    response = client.get("/plotly.js")
    assert response.status_code == 200
    assert response.mimetype == "application/javascript"
    assert len(response.data) > 100_000


# --- upload errors ---

def test_no_file_gives_an_error(client):
    response = client.post("/analyze", data={}, content_type="multipart/form-data")
    assert response.status_code == 400
    assert b"Please choose a file" in response.data


def test_wrong_file_type_is_rejected(client):
    response = post_file(client, b"hello", "notes.txt")
    assert response.status_code == 400
    assert b"Only .py and .zip" in response.data


def test_bad_zip_is_rejected(client):
    response = post_file(client, b"not a zip", "broken.zip")
    assert response.status_code == 400
    assert b"not a valid .zip" in response.data


# --- upload, then results ---

def test_uploading_a_py_file_redirects_to_the_results(client):
    response = post_file(client, SAMPLE.read_bytes(), "calculator.py")
    assert response.status_code == 303
    assert "/results/" in response.headers["Location"]


def test_results_page_shows_the_analysis(client):
    response = client.get(results_url(client))
    assert response.status_code == 200
    assert b"calculator.py" in response.data
    assert b"LOW" in response.data
    assert b"PASS" in response.data
    assert b"View charts" in response.data


def test_results_page_can_be_reopened(client):
    url = results_url(client)
    assert client.get(url).status_code == 200
    assert client.get(url).status_code == 200


def test_unknown_result_id_gives_a_friendly_404(client):
    response = client.get("/results/does-not-exist")
    assert response.status_code == 404
    assert b"no longer available" in response.data


# --- chart pages ---

def test_charts_url_opens_the_first_chart(client):
    response = client.get(results_url(client) + "/charts")
    assert response.status_code == 200
    assert CHART_PAGES["distribution"].encode() in response.data


@pytest.mark.parametrize("chart", list(CHART_PAGES))
def test_every_chart_page_loads(client, chart):
    response = client.get(f"{results_url(client)}/charts/{chart}")
    assert response.status_code == 200
    assert CHART_PAGES[chart].encode() in response.data


def test_unknown_chart_is_404(client):
    response = client.get(results_url(client) + "/charts/nonsense")
    assert response.status_code == 404


def test_charts_for_an_unknown_result_id_is_404(client):
    response = client.get("/results/does-not-exist/charts/scores")
    assert response.status_code == 404


# --- the sub navigation bar is for the landing page only ---

def test_subnav_is_only_on_the_landing_page(client):
    assert b'class="subbar"' in client.get("/").data
    assert b'class="subbar"' not in client.get("/upload").data

    url = results_url(client)
    assert b'class="subbar"' not in client.get(url).data
    assert b'class="subbar"' not in client.get(url + "/charts/scores").data