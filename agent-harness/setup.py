from setuptools import setup, find_packages

setup(
    name="cli-anything-smartmoney",
    version="0.1",
    packages=find_packages(),
    install_requires=[
        "click",
        "requests",
        "python-dotenv"
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-smartmoney=cli_anything_smartmoney.cli:main"
        ]
    }
)