from unittest.mock import patch
from django.test import TestCase, override_settings
import requests

from tracker.tfl import get_status


@override_settings(TFL_APP_KEY="test-api-key")
class TfLStatusTests(TestCase):

    @patch("tracker.tfl.requests.get")
    def test_get_status_good_service(self, mock_get):
        mock_get.return_value.json.return_value = [
            {
                "name": "Central",
                "lineStatuses": [{"statusSeverityDescription": "Good Service"}],
            }
        ]

        result = get_status()

        mock_get.assert_called_once_with(
            "https://api.tfl.gov.uk/Line/central/Status",
            params={"app_key": "test-api-key"},
            timeout=10,
        )
        self.assertEqual(result, {
            "name": "Central",
            "status": "Good Service",
            "reason": None,
        })

    @patch("tracker.tfl.requests.get")
    def test_get_status_with_delays_and_reason(self, mock_get):
        mock_get.return_value.json.return_value = [
            {
                "name": "Central",
                "lineStatuses": [
                    {
                        "statusSeverityDescription": "Minor Delays",
                        "reason": "Central Line: Minor delays due to train cancellations.",
                    }
                ],
            }
        ]

        result = get_status("central")

        mock_get.assert_called_once_with(
            "https://api.tfl.gov.uk/Line/central/Status",
            params={"app_key": "test-api-key"},
            timeout=10,
        )
        self.assertEqual(result, {
            "name": "Central",
            "status": "Minor Delays",
            "reason": "Central Line: Minor delays due to train cancellations.",
        })

    @override_settings(TFL_APP_KEY=None)
    @patch("tracker.tfl.requests.get")
    def test_get_status_without_api_key(self, mock_get):
        mock_get.return_value.json.return_value = [
            {
                "name": "Central",
                "lineStatuses": [{"statusSeverityDescription": "Good Service"}],
            }
        ]

        get_status("central")

        mock_get.assert_called_once_with(
            "https://api.tfl.gov.uk/Line/central/Status",
            params={},
            timeout=10,
        )

    @patch("tracker.tfl.requests.get")
    def test_get_status_http_error(self, mock_get):
        mock_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")

        with self.assertRaises(requests.exceptions.HTTPError):
            get_status("invalid-line")

    @patch("tracker.tfl.requests.get")
    def test_get_status_timeout(self, mock_get):
        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

        with self.assertRaises(requests.exceptions.Timeout):
            get_status("central")
