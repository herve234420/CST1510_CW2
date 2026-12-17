from types import SimpleNamespace

import pandas as pd
import pytest

from app_model.ai import ask_ai, build_data_summary


@pytest.fixture
def country_data():
    return pd.DataFrame([
        {"country": "Rwanda", "continent": "Africa", "cases": 120,
         "deaths": 2, "population": 14000000},
        {"country": "Kenya", "continent": "Africa", "cases": 300,
         "deaths": 5, "population": 55000000},
        {"country": "Japan", "continent": "Asia", "cases": 900,
         "deaths": 10, "population": 125000000},
    ])


def test_country_question_uses_complete_matching_row(country_data):
    answer = ask_ai("What statistics do we have for Rwanda?", country_data, api_key="test")
    assert "Rwanda" in answer
    assert "cases: 120" in answer
    assert "population: 14,000,000" in answer


def test_top_country_question_is_answered_from_local_data(country_data):
    answer = ask_ai("Which 2 countries have the most cases?", country_data, api_key="test")
    assert "Japan: 900" in answer
    assert "Kenya: 300" in answer


def test_continent_ranking_uses_continent_totals(country_data):
    answer = ask_ai("Which continent has the most reported cases?", country_data, api_key="test")
    assert "Asia" in answer
    assert "total reported cases" in answer


def test_general_question_sends_dataset_summary_to_model(country_data):
    captured = {}

    class FakeClient:
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    captured.update(kwargs)
                    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Summary answer"))])

    answer = ask_ai("Summarise the dataset", country_data, api_key="test", client=FakeClient())
    assert answer == "Summary answer"
    summary = captured["messages"][1]["content"]
    assert "900.0" in summary or "900" in summary
    assert "Africa" in summary


def test_data_summary_never_includes_internal_row_id(country_data):
    country_data["row_id"] = [1, 2, 3]
    summary = build_data_summary(country_data)
    assert "row_id" not in summary
