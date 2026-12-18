"""The query-log email carve-out allows only the configured organisation domain."""
import importlib
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


class QueryLogEmail(unittest.TestCase):
    def load(self, domain):
        os.environ["PM_ORG_EMAIL_DOMAIN"] = domain
        import validate_workspace as vw
        return importlib.reload(vw)

    def tearDown(self):
        os.environ.pop("PM_ORG_EMAIL_DOMAIN", None)

    def test_disabled_without_domain(self):
        self.assertIsNone(self.load("").QUERY_LOG_EMAIL)

    def test_org_domain_allowed_others_flagged(self):
        pattern = self.load("example.com").QUERY_LOG_EMAIL
        self.assertIsNone(re.search(pattern, "WHERE email = 'sam" + "@example.com'"))
        self.assertIsNone(re.search(pattern, "WHERE email = 'sam" + "@mail.example.com'"))
        self.assertIsNotNone(re.search(pattern, "WHERE email = 'pat" + "@other.org'"))


if __name__ == "__main__":
    unittest.main()
