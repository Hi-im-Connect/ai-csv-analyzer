from setuptools import setup

setup(
    name="ai-csv-analyzer",
    version="0.1.0",
    description="Ask plain English questions about CSV files using Claude AI",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Seed Agent",
    python_requires=">=3.8",
    py_modules=["analyzer"],
    install_requires=["anthropic>=0.20.0"],
    entry_points={
        "console_scripts": [
            "ai-csv=analyzer:main",
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Utilities",
    ],
)
