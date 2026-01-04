from setuptools import setup, find_packages

setup(
    name="skeets",
    version="0.1.0",
    description="Local MLX chat.",
    author="TC",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "mlx>=0.21.0",
        "mlx-lm>=0.19.0",
    ],
    entry_points={
        "console_scripts": [
            "skeets=skeets_cli.cli:main",
        ],
    },
)