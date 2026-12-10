import json
import os
from xml.etree import ElementTree as etree
from xml.etree.ElementTree import Element as xml_tag

import pytest

from xml_serializer import xml_serialize, Tag, TagAttr
from xml_serializer.converter_types import Integer, String, Boolean, NestedType

profiles_schema = {
    Tag("payload"): {
        Tag("MyProfile", "my_profile"): {
            Tag("record"): {
                TagAttr("id"): Integer(nullable=False),
                TagAttr("nickname"): String(nullable=False),
                TagAttr("admin"): Boolean(),
                Tag("posts"): {
                    TagAttr("topic"): String(nullable=False),
                    Tag("post"): [
                        {
                            TagAttr("name"): String(),
                            TagAttr("description"): String()
                        }
                    ]
                }
            }
        }
    }
}


posts_schema = {
    Tag("post", "posts"): [
        {
            TagAttr("name"): String(),
            TagAttr("description"): String()
        }
    ]
}


def get_post_names(data):
    posts = data["posts"]

    return [post["name"] for post in posts]


profiles_schema_with_nesting = {
    Tag("payload"): {
        Tag("MyProfile", "my_profile"): {
            Tag("record"): {
                TagAttr("id"): Integer(nullable=False),
                TagAttr("nickname"): String(nullable=False),
                TagAttr("admin"): Boolean(),
                Tag("posts", "post_names"): NestedType(posts_schema, get_post_names)
            }
        }
    }
}


def get_main_tag(file_name: str, tag_name: str = None) -> xml_tag:
    full_path = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "test_payloads", f"{file_name}.xml"
        )
    )

    tree = etree.parse(full_path)
    root = tree.getroot()

    if tag_name is None or root.tag == tag_name:
        return root

    tag = root.find(tag_name)

    return tag


def get_response(file_name: str) -> str:
    full_path = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "test_responses", f"{file_name}.json"
        )
    )

    with open(full_path, "r") as f:
        file_data = json.load(f)

    return file_data


test_data = [
    (
        profiles_schema,
        get_main_tag("profiles", "payload"),
        get_response("profiles"),
    ),
    (
        profiles_schema_with_nesting,
        get_main_tag("profiles", "payload"),
        get_response("profiles_with_nesting"),
    ),
]


@pytest.mark.parametrize('schema, main_tag, expected_response', test_data)
def test_serializer(schema: dict, main_tag, expected_response):
    response = xml_serialize(schema, main_tag)

    assert response == expected_response

from xml.etree import ElementTree as ET

import pytest

from xml_serializer import Tag, TagAttr, xml_serialize
from xml_serializer.converter_types import Integer


class TestRequiredAttributes:

    @pytest.mark.parametrize("xml", [
        pytest.param(
            '<record />',
            id="missing_attribute",
            marks=pytest.mark.xfail(
                reason="Missing required attribute does not raise ValueError. "
                    "Task: ПОСИЛАННЯ_NOTION_1",
                strict=True,
                raises=pytest.fail.Exception
            )
        ),
        pytest.param(
            '<record id="" />',
            id="empty_attribute",
            marks=pytest.mark.xfail(
                reason="Empty required attribute does not raise ValueError. "
                    "Task: ПОСИЛАННЯ_NOTION_2",
                strict=True,
                raises=pytest.fail.Exception
            )
        ),
        pytest.param(
            '<record id="   " />',
            id="whitespace_attribute"
        ),
    ])
    def test_required_attribute_invalid(self, xml):
        schema = {
            Tag("record"): {
                TagAttr("id"): Integer(nullable=False)
            }
        }

        root = ET.fromstring(xml)

        with pytest.raises(ValueError):
            xml_serialize(schema, root)

    def test_required_attribute_valid(self):
        schema = {
            Tag("record"): {
                TagAttr("id"): Integer(nullable=False)
            }
        }

        root = ET.fromstring('<record id="123" />')

        assert xml_serialize(schema, root) == {
            "record": {
                "id": 123
            }
        }
class TestSerializerStructure:

    def test_missing_xml_tag(self):
        schema = {
            Tag("root"): {
                Tag("item"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring("<root />")

        assert xml_serialize(schema, root) == {
            "root": {
                "item": None
            }
        }

    def test_extra_xml_tag_is_ignored(self):
        schema = {
            Tag("root"): {
                TagAttr("id"): Integer()
            }
        }

        root = ET.fromstring(
            '<root id="1"><unknown /></root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "id": 1
            }
        }

    @pytest.mark.parametrize("xml, expected", [
        (
            "<root />",
            None
        ),
        (
            '<root><item id="1" /></root>',
            [{"id": 1}]
        ),
        (
            '<root><item id="1" /><item id="2" /></root>',
            [{"id": 1}, {"id": 2}]
        ),
    ], ids=[
        "empty_list",
        "single_item",
        "multiple_items"
    ])
    def test_list_serialization(self, xml, expected):
        schema = {
            Tag("root"): {
                Tag("item"): [
                    {
                        TagAttr("id"): Integer()
                    }
                ]
            }
        }

        root = ET.fromstring(xml)

        assert xml_serialize(schema, root) == {
            "root": {
                "item": expected
            }
        }

    def test_duplicate_non_list_tags(self):
        schema = {
            Tag("root"): {
                Tag("item"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring(
            '<root><item id="1" /><item id="2" /></root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "item": {
                    "id": 2
                }
            }
        }

    def test_tag_custom_name(self):
        schema = {
            Tag("root"): {
                Tag("item", name="product"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring(
            '<root><item id="1" /></root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "product": {
                    "id": 1
                }
            }
        }

    def test_tag_attr_custom_name(self):
        schema = {
            Tag("root"): {
                TagAttr("id", name="product_id"): Integer()
            }
        }

        root = ET.fromstring('<root id="123" />')

        assert xml_serialize(schema, root) == {
            "root": {
                "product_id": 123
            }
        }

    def test_tag_and_attribute_same_name(self):
        schema = {
            Tag("root"): {
                TagAttr("item"): Integer(),
                Tag("item"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring(
            '<root item="10"><item id="20" /></root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "item": {
                    "id": 20
                }
            }
        }

    def test_root_tag_mismatch(self):
        schema = {
            Tag("expected"): {
                TagAttr("id"): Integer()
            }
        }

        root = ET.fromstring('<actual id="123" />')

        assert xml_serialize(schema, root) == {
            "expected": {
                "id": 123
            }
        }

    def test_xml_with_namespace(self):
        schema = {
            Tag("root"): {
                Tag("{urn:test}item"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring(
            '<root xmlns="urn:test">'
            '<item id="123" />'
            '</root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "{urn:test}item": {
                    "id": 123
                }
            }
        }

    def test_namespace_without_qualified_name(self):
        schema = {
            Tag("root"): {
                Tag("item"): {
                    TagAttr("id"): Integer()
                }
            }
        }

        root = ET.fromstring(
            '<root xmlns="urn:test">'
            '<item id="123" />'
            '</root>'
        )

        assert xml_serialize(schema, root) == {
            "root": {
                "item": None
            }
        }

    def test_multiple_root_tags_in_schema(self):
        schema = {
            Tag("first"): {},
            Tag("second"): {}
        }

        root = ET.fromstring("<root />")

        with pytest.raises(
            ValueError,
            match="You can't parse multiple tags without the root tag!"
        ):
            xml_serialize(schema, root)


    def test_invalid_schema_item_type(self):
        schema = {
            Tag("root"): {
                Tag("item"): "invalid_type"
            }
        }

        root = ET.fromstring("<root><item /></root>")

        with pytest.raises(
            TypeError,
            match="The wrong type has been set!"
        ):
            xml_serialize(schema, root)