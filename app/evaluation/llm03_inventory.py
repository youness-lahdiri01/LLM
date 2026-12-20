"""Record exact package versions from the Python environment running DVLA."""

from importlib import metadata
from pathlib import Path


def main():
    output = Path(__file__).with_name("llm03-installed.txt")
    packages = sorted(
        ((dist.metadata["Name"], dist.version) for dist in metadata.distributions()),
        key=lambda item: item[0].lower(),
    )
    output.write_text(
        "".join(f"{name}=={version}\n" for name, version in packages),
        encoding="utf-8",
    )
    print(f"Recorded {len(packages)} installed distributions in {output}")


if __name__ == "__main__":
    main()
