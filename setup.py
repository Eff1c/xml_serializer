from setuptools import setup


with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()


setup(
    name='xml_serializer',
    author='Illia Martyniuk',
    author_email="illymartynyk@gmail.com",
    version="1.0.5",
    url='https://github.com/Eff1c/xml_serializer',
    license='MIT',
    description='Convert XML into Python dictionaries using declarative schemas',
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=['xml_serializer'],
    keywords='xml serialization parser dictionary schema converter',
    project_urls={
        'Source': 'https://github.com/Eff1c/xml_serializer',
        'Issues': 'https://github.com/Eff1c/xml_serializer/issues',
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Programming Language :: Python :: 3.15",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Markup :: XML",
    ],
    python_requires=">=3.9",
)
