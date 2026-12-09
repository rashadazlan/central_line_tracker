from django.test import TestCase
from unittest.mock import patch, Mock
from django.test import TestCase
import requests

# Create your tests here.
from tracker.tfl import get_status

class TfLStatusTests(TestCase):
    
    @patch("myapp.services.requests.get")
    def test_get_status_good_service(self, mock_get):
        """Test normal response with Good Service and no disruption reason."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "id": "central",
                "name": "Central",
                "lineStatuses": [
                    {
                        "statusSeverity": 10,
                        "statusSeverityDescription": "Good Service",
                    }
                ],
            }
        ]
        mock_get.return_value = mock_response

        result = get_status("central")

        mock_get.assert_called_once_with(
            "https://tfl.gov.uk",
            timeout=10
        )
        self.assertEqual(result, {
            "name": "Central",
            "status": "Good Service",
            "reason": None,
        })

    @patch("myapp.services.requests.get")
    def test_get_status_with_delays_and_reason(self, mock_get):
        """Test response when there are delays and a reason string is present."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "id": "victoria",
                "name": "Victoria",
                "lineStatuses": [
                    {
                        "statusSeverity": 6,
                        "statusSeverityDescription": "Severe Delays",
                        "reason": "Severe delays due to an earlier signal failure at Oxford Circus.",
                    }
                ],
            }
        ]
        mock_get.return_value = mock_response

        result = get_status("victoria")

        mock_get.assert_called_once_with(
            "https://tfl.gov.uk",
            timeout=10
        )
        self.assertEqual(result, {
            "name": "Victoria",
            "status": "Severe Delays",
            "reason": "Severe delays due to an earlier signal failure at Oxford Circus.",
        })

    @patch("myapp.services.requests.get")
    def test_get_status_http_error(self, mock_get):
        """Test that HTTP errors (e.g., 404 or 500) raise an HTTPError."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with self.assertRaises(requests.exceptions.HTTPError):
            get_status("invalid-line")

    @patch("myapp.services.requests.get")
    def test_get_status_timeout(self, mock_get):
        """Test that network timeouts are propagated properly."""
        mock_get.side_effect = requests.exceptions.Timeout("Connection timed out")

        with self.assertRaises(requests.exceptions.Timeout):
            get_status("central")

