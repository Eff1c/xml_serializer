# XML Serializer

[![Tests](https://github.com/Eff1c/xml_serializer/actions/workflows/tests.yml/badge.svg?branch=main&event=push)](https://github.com/Eff1c/xml_serializer/actions/workflows/tests.yml)

`xml-serializer` converts XML elements into Python dictionaries using a declarative
schema. It is useful when importing structured XML data from APIs, feeds, or files
and you need to rename fields, convert attribute values to Python types, or process
nested elements without writing repetitive parsing code.

The package uses only the Python standard library at runtime.

## Installation

Install the package from PyPI:

```sh
pip install xml-serializer
```

The PyPI package name is `xml-serializer`, and the Python import name is
`xml_serializer`.

## Python compatibility

Python 3.9 or later is required. The package has been tested on Python 3.9,
3.10, 3.11, 3.12, 3.13, 3.14, and 3.15.

## Quick start

Define a schema using `Tag` and `TagAttr`, parse the XML with
`xml.etree.ElementTree`, and pass the root element to `xml_serialize`.

```python
from xml.etree import ElementTree as etree

from xml_serializer import Tag, TagAttr, xml_serialize
from xml_serializer.converter_types import Integer, String, Boolean

root = etree.fromstring('<record id="1" nickname="eff1c" admin="true" />')

schema = {
    Tag("record"): {
        TagAttr("id"): Integer(nullable=False),
        TagAttr("nickname"): String(),
        TagAttr("admin"): Boolean(),
    }
}

result = xml_serialize(schema, root)

assert result == {"record": {"id": 1, "nickname": "eff1c", "admin": True}}
print(result)
```

## Complete example

The following example converts nested XML elements and a list of posts. It also
renames the XML tag `MyProfile` to `my_profile` in the resulting dictionary.

```python
from xml.etree import ElementTree as etree

from xml_serializer import Tag, TagAttr, xml_serialize
from xml_serializer.converter_types import Integer, String, Boolean

xml_data = """<payload>
    <MyProfile>
        <record id="1" nickname="eff1c" admin="true">
            <posts topic="something">
                <post name="test post" description="It's my test post." />
                <post name="python xml_serializer" description="It's very useful module!" />
            </posts>
        </record>
    </MyProfile>
</payload>"""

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
                            TagAttr("description"): String(),
                        }
                    ],
                },
            },
        },
    },
}

root = etree.fromstring(xml_data)
response = xml_serialize(profiles_schema, root)

expected = {
    "payload": {
        "my_profile": {
            "record": {
                "id": 1,
                "nickname": "eff1c",
                "admin": True,
                "posts": {
                    "topic": "something",
                    "post": [
                        {"name": "test post", "description": "It's my test post."},
                        {
                            "name": "python xml_serializer",
                            "description": "It's very useful module!",
                        },
                    ],
                },
            },
        },
    },
}

assert response == expected
print(response)
```

For XML stored in a file, use `etree.parse("profiles.xml").getroot()` instead
of `etree.fromstring(xml_data)`. Pass the element corresponding to the root of
your schema directly to `xml_serialize`.

## Schema

A schema is a Python dictionary with one root `Tag` and nested definitions:

- `Tag` describes an XML element.
- `TagAttr` describes an attribute of the current XML element.
- A dictionary describes nested fields.
- A list containing one dictionary describes repeated child elements.

Both `Tag` and `TagAttr` accept two parameters:

- `field_name`: the original name of the XML element or attribute.
- `name`: an optional output key. It defaults to `field_name`.

### Field data types

The built-in attribute converters are available from
`xml_serializer.converter_types`:

| Converter | Result |
| --- | --- |
| `String` | `str` |
| `Integer` | `int` |
| `Float` | `float` (accepts a comma or dot as the decimal separator) |
| `Boolean` | `bool` (`true`, case-insensitive, becomes `True`; other non-empty values become `False`) |

Converters strip surrounding whitespace from non-empty input strings.

The `nullable` parameter defaults to `True`. When serializing attributes:

- With `nullable=True`, a missing attribute returns `None`, an empty attribute
  remains an empty string, and a whitespace-only attribute returns `None`.
- With `nullable=False`, a missing, empty, or whitespace-only attribute raises
  `ValueError`.

Invalid numeric values also raise `ValueError`.

### NestedType

`NestedType` processes a nested schema with a custom function. It accepts a
`schema` and a callable `data_handling_function`. This is useful when the output
structure should differ from the original XML structure.

```python
from xml.etree import ElementTree as etree

from xml_serializer import Tag, TagAttr, xml_serialize
from xml_serializer.converter_types import Boolean, String, NestedType

posts_schema = {
    Tag("post", "posts"): [
        {
            TagAttr("name"): String(),
            TagAttr("description"): String(),
        }
    ]
}


def get_post_names(data):
    return [post["name"] for post in data["posts"]]


schema_with_nesting = {
    Tag("record"): {
        TagAttr("admin"): Boolean(),
        Tag("posts", "post_names"): NestedType(posts_schema, get_post_names),
    }
}

root = etree.fromstring("""<record admin="true">
    <posts>
        <post name="test post" description="It's my test post." />
        <post name="python xml_serializer" description="It's very useful module!" />
    </posts>
</record>""")

result = xml_serialize(schema_with_nesting, root)

assert result == {
    "record": {
        "admin": True,
        "post_names": ["test post", "python xml_serializer"],
    }
}
print(result)
```

### Custom types

Create a custom attribute converter by subclassing `AbstractType` and
implementing `convert_method`. The base class handles string validation,
whitespace trimming, and nullable conversion.

```python
from xml.etree import ElementTree as etree

from xml_serializer import Tag, TagAttr, xml_serialize
from xml_serializer.abstract_type import AbstractType


class UppercaseString(AbstractType):
    """Convert a string to uppercase."""

    def convert_method(self, value: str) -> str:
        return value.upper()


root = etree.fromstring('<record name="hello" />')
schema = {Tag("record"): {TagAttr("name"): UppercaseString()}}
result = xml_serialize(schema, root)

assert result == {"record": {"name": "HELLO"}}
print(result)
```

## Limitations

- Values are extracted from XML attributes. Text inside an element (for example,
  `<name>John</name>`) is not supported by the built-in schema converters.
- The schema must describe a single root element.

## Running tests

Clone the repository and create a virtual environment from its root:

```sh
python -m venv .venv
```

Activate it on Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```sh
source .venv/bin/activate
```

Install the local package and test dependencies, then run the test suite:

```sh
python -m pip install .
python -m pip install -r tests/testing_requirements.txt
python -m pytest
```

## License

This project is distributed under the [MIT License](https://github.com/Eff1c/xml_serializer/blob/main/LICENSE).
