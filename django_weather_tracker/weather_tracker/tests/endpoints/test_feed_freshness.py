from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from weather_tracker.tests.endpoints.helpers import (
    EASTERN_FORECAST,
    GET_REQUEST,
    WeatherEndpointTestCase,
    feed,
)

SCRAPED_AT = datetime(2026, 12, 2, 1, 30, tzinfo=timezone.utc)


class TestFeedFreshness(WeatherEndpointTestCase):

    def at(self, moment):
        return patch("django.utils.timezone.now", return_value=moment)

    def report_at(self, moment):
        with self.at(moment):
            response = self.client.get("/weather-report/")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def scrape_at(self, moment, xml):
        with self.at(moment), patch(GET_REQUEST, return_value=xml):
            return self.scrape()

    def test_never_checked__is_stale_with_no_check_time(self):
        report = self.report_at(SCRAPED_AT)

        self.assertIsNone(report["checked_at"])
        self.assertTrue(report["stale"])

    def test_recent_check__is_fresh_and_gives_the_check_time(self):
        self.scrape_at(SCRAPED_AT, feed(EASTERN_FORECAST))

        report = self.report_at(SCRAPED_AT + timedelta(hours=2))

        self.assertEqual(report["checked_at"], "2026-12-02T01:30:00Z")
        self.assertFalse(report["stale"])

    def test_check_older_than_two_hours__is_stale(self):
        self.scrape_at(SCRAPED_AT, feed(EASTERN_FORECAST))

        report = self.report_at(SCRAPED_AT + timedelta(hours=2, minutes=1))

        self.assertTrue(report["stale"])

    def test_scrape_with_nothing_new__still_counts_as_a_check(self):
        self.scrape_at(SCRAPED_AT, feed(EASTERN_FORECAST))
        later = SCRAPED_AT + timedelta(hours=3)
        self.scrape_at(later, feed(EASTERN_FORECAST))

        report = self.report_at(later)

        self.assertEqual(report["checked_at"], "2026-12-02T04:30:00Z")
        self.assertFalse(report["stale"])

    def test_failed_scrape__does_not_count_as_a_check(self):
        self.scrape_at(SCRAPED_AT, feed(EASTERN_FORECAST))
        failed = self.scrape_at(SCRAPED_AT + timedelta(hours=1), "<html>down</html")

        report = self.report_at(SCRAPED_AT + timedelta(hours=3))

        self.assertEqual(failed.status_code, 502)
        self.assertEqual(report["checked_at"], "2026-12-02T01:30:00Z")
        self.assertTrue(report["stale"])
