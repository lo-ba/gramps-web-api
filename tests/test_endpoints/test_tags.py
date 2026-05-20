#
# Gramps Web API - A RESTful API for the Gramps genealogy program
#
# Copyright (C) 2020      Christopher Horn
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
#

"""Tests for the /api/tags endpoints using example_gramps."""

import unittest
from uuid import uuid4

from . import BASE_URL, get_object_count, get_test_client
from .util import fetch_header
from .checks import (
    check_boolean_parameter,
    check_conforms_to_openapi_schema,
    check_invalid_semantics,
    check_keys_parameter,
    check_paging_parameters,
    check_requires_token,
    check_resource_missing,
    check_skipkeys_parameter,
    check_sort_parameter,
    check_strip_parameter,
    check_success,
    check_totals,
)

TEST_URL = BASE_URL + "/tags/"


def make_handle() -> str:
    """Create a pseudo-random handle for test objects."""
    return str(uuid4())


class TestTags(unittest.TestCase):
    """Test cases for the /api/tags endpoint for a list of tags."""

    @classmethod
    def setUpClass(cls):
        """Test class setup."""
        cls.client = get_test_client()

    def test_get_tags_requires_token(self):
        """Test authorization required."""
        check_requires_token(self, TEST_URL)

    def test_get_tags_conforms_to_schema(self):
        """Test conforms to schema."""
        check_conforms_to_openapi_schema(self, TEST_URL, "Tag")

    def test_get_tags_expected_results_total(self):
        """Test expected number of results returned."""
        check_totals(self, TEST_URL, get_object_count("tags"))

    def test_get_tags_expected_results(self):
        """Test some expected results returned."""
        rv = check_success(self, TEST_URL)
        # check first expected record
        self.assertEqual(rv[0]["handle"], "bb80c229eef1ee1a3ec")
        # check last expected record
        self.assertEqual(rv[-1]["handle"], "bb80c2b235b0a1b3f49")

    def test_get_tags_validate_semantics(self):
        """Test invalid parameters and values."""
        check_invalid_semantics(self, TEST_URL + "?junk_parm=1")

    def test_get_tags_parameter_strip_validate_semantics(self):
        """Test invalid strip parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?strip", check="boolean")

    def test_get_tags_parameter_strip_expected_result(self):
        """Test strip parameter produces expected result."""
        check_strip_parameter(self, TEST_URL)

    def test_get_tags_parameter_keys_validate_semantics(self):
        """Test invalid keys parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?keys", check="base")

    def test_get_tags_parameter_keys_expected_result_single_key(self):
        """Test keys parameter for some single keys produces expected result."""
        check_keys_parameter(self, TEST_URL, ["change", "handle", "priority"])

    def test_get_tags_parameter_keys_expected_result_multiple_keys(self):
        """Test keys parameter for multiple keys produces expected result."""
        check_keys_parameter(
            self, TEST_URL, [",".join(["change", "handle", "priority"])]
        )

    def test_get_tags_parameter_skipkeys_validate_semantics(self):
        """Test invalid skipkeys parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?skipkeys", check="base")

    def test_get_tags_parameter_skipkeys_expected_result_single_key(self):
        """Test skipkeys parameter for some single keys produces expected result."""
        check_skipkeys_parameter(self, TEST_URL, ["change", "handle", "priority"])

    def test_get_tags_parameter_skipkeys_expected_result_multiple_keys(self):
        """Test skipkeys parameter for multiple keys produces expected result."""
        check_skipkeys_parameter(
            self, TEST_URL, [",".join(["change", "handle", "priority"])]
        )

    def test_get_tags_parameter_page_validate_semantics(self):
        """Test invalid page parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?page", check="number")

    def test_get_tags_parameter_pagesize_validate_semantics(self):
        """Test invalid pagesize parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?pagesize", check="number")

    def test_get_tags_parameter_page_pagesize_expected_result(self):
        """Test page and pagesize parameters produce expected result."""
        check_paging_parameters(self, TEST_URL + "?keys=handle", 1, join="&")

    def test_get_tags_parameter_sort_validate_semantics(self):
        """Test invalid sort parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?sort", check="list")

    def test_get_tags_parameter_sort_change_ascending_expected_result(self):
        """Test sort parameter change ascending result."""
        check_sort_parameter(self, TEST_URL, "change")

    def test_get_tags_parameter_sort_change_descending_expected_result(self):
        """Test sort parameter change descending result."""
        check_sort_parameter(self, TEST_URL, "change", direction="-")

    def test_get_tags_parameter_sort_name_ascending_expected_result(self):
        """Test sort parameter name ascending result."""
        rv = check_success(self, TEST_URL + "?sort=name&keys=name")
        self.assertEqual(rv[0]["name"], "complete")
        self.assertEqual(rv[-1]["name"], "ToDo")

    def test_get_tags_parameter_sort_name_descending_expected_result(self):
        """Test sort parameter name descending result."""
        rv = check_success(self, TEST_URL + "?sort=-name&keys=name")
        self.assertEqual(rv[0]["name"], "ToDo")
        self.assertEqual(rv[-1]["name"], "complete")

    def test_get_tags_parameter_sort_color_ascending_expected_result(self):
        """Test sort parameter color ascending result."""
        check_sort_parameter(self, TEST_URL, "color")

    def test_get_tags_parameter_sort_color_descending_expected_result(self):
        """Test sort parameter color descending result."""
        check_sort_parameter(self, TEST_URL, "color", direction="-")

    def test_get_tags_parameter_sort_priority_ascending_expected_result(self):
        """Test sort parameter priority ascending result."""
        check_sort_parameter(self, TEST_URL, "priority")

    def test_get_tags_parameter_sort_priority_descending_expected_result(self):
        """Test sort parameter priority descending result."""
        check_sort_parameter(self, TEST_URL, "priority", direction="-")

    def test_get_tags_parameter_backlinks_validate_semantics(self):
        """Test invalid backlinks parameter and values."""
        check_invalid_semantics(self, TEST_URL + "?backlinks", check="boolean")

    def test_get_tags_parameter_backlinks_expected_result(self):
        """Test backlinks expected result."""
        rv = check_success(self, TEST_URL + "?page=1&keys=backlinks&backlinks=1")
        self.assertIn("JF5KQC2L6ABI0MVD3E", rv[0]["backlinks"]["person"])


class TestTagsHandle(unittest.TestCase):
    """Test cases for the /api/tags/{handle} endpoint for a tag."""

    @classmethod
    def setUpClass(cls):
        """Test class setup."""
        cls.client = get_test_client()

    def test_get_tags_handle_requires_token(self):
        """Test authorization required."""
        check_requires_token(self, TEST_URL + "bb80c2b235b0a1b3f49")

    def test_get_tags_handle_conforms_to_schema(self):
        """Test confors to schema."""
        check_conforms_to_openapi_schema(self, TEST_URL + "bb80c2b235b0a1b3f49", "Tag")

    def test_get_tags_handle_missing_content(self):
        """Test response for missing handle."""
        check_resource_missing(self, TEST_URL + "missing")

    def test_get_tags_handle_expected_result(self):
        """Test expected result returned."""
        rv = check_success(self, TEST_URL + "bb80c2b235b0a1b3f49")
        self.assertEqual(rv["name"], "ToDo")

    def test_get_tags_handle_validate_semantics(self):
        """Test invalid parameters and values."""
        check_invalid_semantics(self, TEST_URL + "bb80c2b235b0a1b3f49?junk=1")

    def test_get_tags_handle_parameter_strip_validate_semantics(self):
        """Test invalid strip parameter and values."""
        check_invalid_semantics(
            self, TEST_URL + "bb80c2b235b0a1b3f49?strip", check="boolean"
        )

    def test_get_tags_handle_parameter_strip_expected_result(self):
        """Test strip parameter produces expected result."""
        check_strip_parameter(self, TEST_URL + "bb80c2b235b0a1b3f49", paginate=False)

    def test_get_tags_handle_parameter_keys_validate_semantics(self):
        """Test invalid keys parameter and values."""
        check_invalid_semantics(
            self, TEST_URL + "bb80c2b235b0a1b3f49?keys", check="base"
        )

    def test_get_tags_handle_parameter_keys_expected_result_single_key(self):
        """Test keys parameter for some single keys produces expected result."""
        check_keys_parameter(
            self, TEST_URL + "bb80c2b235b0a1b3f49", ["change", "handle", "priority"]
        )

    def test_get_tags_handle_parameter_keys_expected_result_multiple_keys(self):
        """Test keys parameter for multiple keys produces expected result."""
        check_keys_parameter(
            self,
            TEST_URL + "bb80c2b235b0a1b3f49",
            [",".join(["change", "handle", "priority"])],
        )

    def test_get_tags_handle_parameter_skipkeys_validate_semantics(self):
        """Test invalid skipkeys parameter and values."""
        check_invalid_semantics(
            self, TEST_URL + "bb80c2b235b0a1b3f49?skipkeys", check="base"
        )

    def test_get_tags_handle_parameter_skipkeys_expected_result_single_key(self):
        """Test skipkeys parameter for some single keys produces expected result."""
        check_skipkeys_parameter(
            self, TEST_URL + "bb80c2b235b0a1b3f49", ["change", "handle", "priority"]
        )

    def test_get_tags_handle_parameter_skipkeys_expected_result_multiple_keys(self):
        """Test skipkeys parameter for multiple keys produces expected result."""
        check_skipkeys_parameter(
            self,
            TEST_URL + "bb80c2b235b0a1b3f49",
            [",".join(["change", "handle", "priority"])],
        )

    def test_get_tags_handle_parameter_backlinks_validate_semantics(self):
        """Test invalid backlinks parameter and values."""
        check_invalid_semantics(
            self, TEST_URL + "bb80c2b235b0a1b3f49?backlinks", check="boolean"
        )

    def test_get_tags_handle_parameter_backlinks_expected_result(self):
        """Test backlinks expected result."""
        rv = check_boolean_parameter(
            self, TEST_URL + "bb80c2b235b0a1b3f49", "backlinks"
        )
        for key in ["b39ff01f75c1f76859a", "b39fe2e143d1e599450"]:
            self.assertIn(key, rv["backlinks"]["note"])

    def test_get_tags_handle_parameter_backlinks_expected_results_extended(self):
        """Test backlinks extended result."""
        rv = check_success(
            self, TEST_URL + "bb80c2b235b0a1b3f49?backlinks=1&extend=backlinks"
        )
        self.assertIn("backlinks", rv)
        self.assertIn("extended", rv)
        self.assertIn("backlinks", rv["extended"])
        for obj in rv["extended"]["backlinks"]["person"]:
            self.assertIn(obj["handle"], ["GNUJQCL9MD64AM56OH"])

    def test_put_tag_edit_name(self):
        """Test that a tag's name can be updated via PUT."""
        handle = "bb80c2b235b0a1b3f49"
        header = fetch_header(self.client)
        rv = self.client.get(TEST_URL + handle, headers=header)
        self.assertEqual(rv.status_code, 200)
        tag = rv.json
        original_name = tag["name"]
        try:
            tag["name"] = "ToDo-edited"
            rv = self.client.put(TEST_URL + handle, json=tag, headers=header)
            self.assertEqual(rv.status_code, 200)
            rv = self.client.get(TEST_URL + handle, headers=header)
            self.assertEqual(rv.status_code, 200)
            self.assertEqual(rv.json["name"], "ToDo-edited")
        finally:
            # restore original name
            tag["name"] = original_name
            rv_restore = self.client.put(TEST_URL + handle, json=tag, headers=header)
            self.assertEqual(rv_restore.status_code, 200)


class TestTagsApplyByRelationship(unittest.TestCase):
    """Test cases for relationship-based tag application endpoint."""

    @classmethod
    def setUpClass(cls):
        """Test class setup."""
        cls.client = get_test_client()

    def _create_person(self, first_name: str, surname: str, headers):
        handle = make_handle()
        person = {
            "_class": "Person",
            "handle": handle,
            "primary_name": {
                "_class": "Name",
                "surname_list": [{"_class": "Surname", "surname": surname}],
                "first_name": first_name,
            },
            "gender": 1,
        }
        rv = self.client.post("/api/people/", json=person, headers=headers)
        self.assertEqual(rv.status_code, 201)
        return handle

    def _create_family(self, father_handle: str, mother_handle: str, children, headers):
        family = {
            "_class": "Family",
            "handle": make_handle(),
            "father_handle": father_handle,
            "mother_handle": mother_handle,
            "child_ref_list": [{"_class": "ChildRef", "ref": child} for child in children],
        }
        rv = self.client.post("/api/families/", json=family, headers=headers)
        self.assertEqual(rv.status_code, 201)

    def test_apply_tag_relationship_descendants_without_spouses(self):
        """Tag descendants from seed person excluding spouses by default."""
        headers = fetch_header(self.client)

        tag_handle = make_handle()
        rv = self.client.post(
            "/api/tags/", json={"handle": tag_handle, "name": "FamilyA"}, headers=headers
        )
        self.assertEqual(rv.status_code, 201)

        grandparent = self._create_person("Grand", "Line", headers)
        grandparent_spouse = self._create_person("GrandSpouse", "Line", headers)
        parent = self._create_person("Parent", "Line", headers)
        parent_spouse = self._create_person("ParentSpouse", "Line", headers)
        child = self._create_person("Child", "Line", headers)

        self._create_family(grandparent, grandparent_spouse, [parent], headers)
        self._create_family(parent, parent_spouse, [child], headers)

        rv = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": tag_handle,
                "seed_person_handle": parent,
                "mode": "descendants",
                "dry_run": False,
            },
            headers=headers,
        )
        self.assertEqual(rv.status_code, 200)
        self.assertEqual(rv.json["updated_people"], 2)
        self.assertEqual(set(rv.json["updated_handles"]), {parent, child})

        rv_parent_spouse = self.client.get(f"/api/people/{parent_spouse}", headers=headers)
        self.assertEqual(rv_parent_spouse.status_code, 200)
        self.assertNotIn(tag_handle, rv_parent_spouse.json.get("tag_list", []))

    def test_apply_tag_relationship_descendants_with_spouses_dry_run(self):
        """Dry run includes spouses and does not mutate person tag lists."""
        headers = fetch_header(self.client)

        tag_handle = make_handle()
        rv = self.client.post(
            "/api/tags/", json={"handle": tag_handle, "name": "FamilyB"}, headers=headers
        )
        self.assertEqual(rv.status_code, 201)

        parent = self._create_person("Parent2", "Line", headers)
        parent_spouse = self._create_person("ParentSpouse2", "Line", headers)
        child = self._create_person("Child2", "Line", headers)
        self._create_family(parent, parent_spouse, [child], headers)

        rv = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": tag_handle,
                "seed_person_handle": parent,
                "mode": "descendants",
                "include_spouses": True,
                "dry_run": True,
            },
            headers=headers,
        )
        self.assertEqual(rv.status_code, 200)
        self.assertEqual(set(rv.json["updated_handles"]), {parent, parent_spouse, child})

        rv_seed = self.client.get(f"/api/people/{parent}", headers=headers)
        self.assertEqual(rv_seed.status_code, 200)
        self.assertNotIn(tag_handle, rv_seed.json.get("tag_list", []))

    def test_apply_tag_relationship_idempotent_second_run(self):
        """Applying the same relation tag twice is idempotent."""
        headers = fetch_header(self.client)

        tag_handle = make_handle()
        rv = self.client.post(
            "/api/tags/", json={"handle": tag_handle, "name": "FamilyC"}, headers=headers
        )
        self.assertEqual(rv.status_code, 201)

        parent = self._create_person("Parent3", "Line", headers)
        child = self._create_person("Child3", "Line", headers)
        spouse = self._create_person("Spouse3", "Line", headers)
        self._create_family(parent, spouse, [child], headers)

        rv_first = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": tag_handle,
                "seed_person_handle": parent,
                "mode": "descendants",
                "dry_run": False,
            },
            headers=headers,
        )
        self.assertEqual(rv_first.status_code, 200)
        self.assertEqual(rv_first.json["updated_people"], 2)

        rv_second = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": tag_handle,
                "seed_person_handle": parent,
                "mode": "descendants",
                "dry_run": False,
            },
            headers=headers,
        )
        self.assertEqual(rv_second.status_code, 200)
        self.assertEqual(rv_second.json["updated_people"], 0)
        self.assertEqual(rv_second.json["already_tagged"], 2)

    def test_apply_tag_relationship_missing_seed_or_tag(self):
        """Missing seed person or tag handle returns 404."""
        headers = fetch_header(self.client)
        existing_person = self._create_person("Seed4", "Line", headers)

        rv_missing_tag = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": "missing-tag-handle",
                "seed_person_handle": existing_person,
                "mode": "both",
            },
            headers=headers,
        )
        self.assertEqual(rv_missing_tag.status_code, 404)

        tag_handle = make_handle()
        rv = self.client.post(
            "/api/tags/", json={"handle": tag_handle, "name": "FamilyD"}, headers=headers
        )
        self.assertEqual(rv.status_code, 201)

        rv_missing_person = self.client.post(
            "/api/tags/apply-by-relationship/",
            json={
                "tag_handle": tag_handle,
                "seed_person_handle": "missing-person-handle",
                "mode": "both",
            },
            headers=headers,
        )
        self.assertEqual(rv_missing_person.status_code, 404)
