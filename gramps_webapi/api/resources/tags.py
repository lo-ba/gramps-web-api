#
# Gramps Web API - A RESTful API for the Gramps genealogy program
#
# Copyright (C) 2020      David Straub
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

"""Tag API resource."""

from collections import deque
from typing import Dict, Set

from flask import Response
from gramps.gen.db import DbTxn
from gramps.gen.errors import HandleError
from marshmallow import Schema
from webargs import fields, validate

from ...auth.const import PERM_EDIT_OBJ
from ..auth import require_permissions
from ..blueprint import api_blueprint
from ..util import abort_with_message, get_db_handle
from . import ProtectedResource
from .emit import GrampsJSONEncoder
from .schemas import TagApplyByRelationResultSchema
from .base import (
    GrampsObjectProtectedResource,
    GrampsObjectResourceHelper,
    GrampsObjectsProtectedResource,
)



class TagResourceHelper(GrampsObjectResourceHelper):
    """Tag resource helper."""

    gramps_class_name = "Tag"


class TagResource(GrampsObjectProtectedResource, TagResourceHelper):
    """Tag resource."""


class TagsResource(GrampsObjectsProtectedResource, TagResourceHelper):
    """Tags resource."""


class TagApplyByRelationBodySchema(Schema):
    """Body schema for tag assignment by relation."""

    tag_handle = fields.Str(
        required=True,
        validate=validate.Length(min=1),
        metadata={"description": "Handle of the tag to apply."},
    )
    seed_person_handle = fields.Str(
        required=True,
        validate=validate.Length(min=1),
        metadata={"description": "Handle of the seed person used for traversal."},
    )
    mode = fields.Str(
        required=False,
        load_default="both",
        validate=validate.OneOf(["ancestors", "descendants", "both"]),
        metadata={"description": "Traversal mode from the seed person."},
    )
    include_spouses = fields.Boolean(
        required=False,
        load_default=False,
        metadata={"description": "If true, include spouses encountered during traversal."},
    )
    max_generations = fields.Integer(
        required=False,
        allow_none=True,
        load_default=None,
        validate=validate.Range(min=1),
        metadata={
            "description": "Maximum number of relationship steps to traverse. If omitted, traverse all reachable generations in selected mode."
        },
    )
    dry_run = fields.Boolean(
        required=False,
        load_default=False,
        metadata={"description": "If true, compute impact without writing changes."},
    )


class TagApplyByRelationResource(ProtectedResource, GrampsJSONEncoder):
    """Apply a tag to related people from a seed person."""

    @staticmethod
    def _add_person(handle: str | None, next_distance: int, queue: deque) -> None:
        if handle:
            queue.append((handle, next_distance))

    def _queue_ancestors(
        self,
        db_handle,
        person,
        next_distance: int,
        queue: deque,
        include_spouses: bool,
    ) -> None:
        for family_handle in person.get_parent_family_handle_list():
            try:
                family = db_handle.get_family_from_handle(family_handle)
            except HandleError:
                continue
            self._add_person(family.get_father_handle(), next_distance, queue)
            self._add_person(family.get_mother_handle(), next_distance, queue)

    def _queue_descendants(
        self,
        db_handle,
        person,
        next_distance: int,
        queue: deque,
        include_spouses: bool,
    ) -> None:
        for family_handle in person.get_family_handle_list():
            try:
                family = db_handle.get_family_from_handle(family_handle)
            except HandleError:
                continue
            for child_ref in family.get_child_ref_list():
                self._add_person(child_ref.ref, next_distance, queue)
            if include_spouses:
                for spouse_handle in (family.get_father_handle(), family.get_mother_handle()):
                    if spouse_handle and spouse_handle != person.handle:
                        self._add_person(spouse_handle, next_distance, queue)

    @api_blueprint.response(200, TagApplyByRelationResultSchema())
    @api_blueprint.arguments(TagApplyByRelationBodySchema(), location="json")
    def post(self, body: Dict) -> Response:
        """Apply a tag to ancestors/descendants of a seed person."""
        require_permissions([PERM_EDIT_OBJ])
        db_handle = get_db_handle(readonly=False)

        try:
            db_handle.get_tag_from_handle(body["tag_handle"])
        except HandleError:
            abort_with_message(404, f"Tag {body['tag_handle']} not found")

        try:
            db_handle.get_person_from_handle(body["seed_person_handle"])
        except HandleError:
            abort_with_message(404, f"Person {body['seed_person_handle']} not found")

        mode = body["mode"]
        include_spouses = body["include_spouses"]
        max_generations = body["max_generations"]
        dry_run = body["dry_run"]

        queue = deque([(body["seed_person_handle"], 0)])
        visited: Set[str] = set()
        target_people: Set[str] = set()

        while queue:
            person_handle, distance = queue.popleft()
            if person_handle in visited:
                continue
            if max_generations is not None and distance > max_generations:
                continue
            visited.add(person_handle)

            try:
                person = db_handle.get_person_from_handle(person_handle)
            except HandleError:
                continue

            target_people.add(person_handle)
            next_distance = distance + 1

            if mode in ("ancestors", "both"):
                self._queue_ancestors(
                    db_handle, person, next_distance, queue, include_spouses
                )
            if mode in ("descendants", "both"):
                self._queue_descendants(
                    db_handle, person, next_distance, queue, include_spouses
                )

        updated_handles = []
        already_tagged = 0
        if not dry_run:
            with DbTxn("Apply tag by relationship", db_handle) as trans:
                for person_handle in sorted(target_people):
                    person = db_handle.get_person_from_handle(person_handle)
                    if body["tag_handle"] in person.get_tag_list():
                        already_tagged += 1
                        continue
                    person.add_tag(body["tag_handle"])
                    db_handle.commit_person(person, trans)
                    updated_handles.append(person_handle)
        else:
            for person_handle in target_people:
                person = db_handle.get_person_from_handle(person_handle)
                if body["tag_handle"] in person.get_tag_list():
                    already_tagged += 1
                else:
                    updated_handles.append(person_handle)

        payload = {
            "tag_handle": body["tag_handle"],
            "seed_person_handle": body["seed_person_handle"],
            "mode": mode,
            "include_spouses": include_spouses,
            "max_generations": max_generations,
            "dry_run": dry_run,
            "visited_people": len(visited),
            "target_people": len(target_people),
            "updated_people": len(updated_handles),
            "already_tagged": already_tagged,
            "updated_handles": sorted(updated_handles),
        }
        return self.response(200, payload)
