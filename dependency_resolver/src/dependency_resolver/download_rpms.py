#!/usr/bin/env python3
"""
RPM Package Downloader
Downloads specified RPM packages from a repository to a local directory.
"""

import argparse
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import List


class RPMDownloader:
    """Download RPM packages from repositories."""

    # Common RPM repository mirrors
    REPOS = {
        "fedora": "https://mirrors.kernel.org/fedora/releases/{version}/Everything/{arch}/os/Packages/",
        "centos": "http://mirror.centos.org/centos/{version}/BaseOS/{arch}/os/Packages/",
        "almalinux": "https://mirrors.almalinux.org/almalinux/{version}/BaseOS/{arch}/os/Packages/",
    }

    def __init__(
        self,
        output_dir: str,
        repo: str = "fedora",
        version: str = "38",
        arch: str = "x86_64",
    ):
        """
        Initialize RPM downloader.

        Args:
            output_dir: Directory to save downloaded RPMs
            repo: Repository name (fedora, centos, almalinux)
            version: Distribution version (e.g., 38 for Fedora 38)
            arch: Architecture (x86_64, aarch64, etc.)
        """
        self.output_dir = Path(output_dir)
        self.repo = repo
        self.version = version
        self.arch = arch

        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Output directory: {self.output_dir.resolve()}")

    def get_repo_url(self) -> str:
        """Get the repository base URL."""
        if self.repo not in self.REPOS:
            raise ValueError(
                f"Unknown repository: {self.repo}. Available: {list(self.REPOS.keys())}"
            )

        return self.REPOS[self.repo].format(version=self.version, arch=self.arch)

    def download_with_dnf(self, packages: List[str]) -> bool:
        """
        Download packages using dnf (Linux only).

        Args:
            packages: List of package names to download

        Returns:
            True if successful, False otherwise
        """
        try:
            cmd = ["dnf", "download", "--destdir", str(self.output_dir)] + packages
            print(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(result.stdout)
            return True
        except FileNotFoundError:
            print(
                "Error: dnf not found. You need to run this on a system with dnf installed."
            )
            return False
        except subprocess.CalledProcessError as e:
            print(f"Error downloading packages: {e.stderr}")
            return False

    def download_with_yum(self, packages: List[str]) -> bool:
        """
        Download packages using yum (older systems).

        Args:
            packages: List of package names to download

        Returns:
            True if successful, False otherwise
        """
        try:
            cmd = ["yum", "download", "--destdir", str(self.output_dir)] + packages
            print(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(result.stdout)
            return True
        except FileNotFoundError:
            print(
                "Error: yum not found. You need to run this on a system with yum installed."
            )
            return False
        except subprocess.CalledProcessError as e:
            print(f"Error downloading packages: {e.stderr}")
            return False

    def download_package(self, package_name: str) -> bool:
        """
        Download a single package by searching common mirrors.

        Args:
            package_name: Name of the package to download

        Returns:
            True if successful, False otherwise
        """
        # Try common naming patterns
        patterns = [
            f"{package_name}-*.rpm",
            f"{package_name}*.rpm",
        ]

        repo_url = self.get_repo_url()
        print(f"Searching for {package_name} in {repo_url}")

        # This would require listing directory contents, which is complex
        # Better to use system package managers if available
        print("Note: Direct HTTP download not fully implemented.")
        print("Please use dnf/yum on a Linux system, or provide direct RPM URLs.")
        return False

    def download_from_urls(self, urls: List[str]) -> int:
        """
        Download RPMs from direct URLs.

        Args:
            urls: List of direct RPM URLs

        Returns:
            Number of successfully downloaded packages
        """
        success_count = 0

        for url in urls:
            filename = url.split("/")[-1]
            filepath = self.output_dir / filename

            if filepath.exists():
                print(f"[SKIP] {filename} already exists")
                success_count += 1
                continue

            try:
                print(f"Downloading {filename}...", end=" ")
                urllib.request.urlretrieve(url, filepath)
                print("Done")
                success_count += 1
            except urllib.error.URLError as e:
                print(f"Failed - {e}")
            except Exception as e:
                print(f"Error - {e}")

        return success_count

    def list_downloaded_packages(self) -> None:
        """List all downloaded RPM packages."""
        rpms = list(self.output_dir.glob("*.rpm"))
        if not rpms:
            print("No RPM packages found in output directory.")
            return

        print(f"\nDownloaded packages ({len(rpms)}):")
        for rpm in sorted(rpms):
            size_mb = rpm.stat().st_size / (1024 * 1024)
            print(f"  {rpm.name} ({size_mb:.2f} MB)")

    def read_package_list(self, file_path: str) -> List[str]:
        """
        Read package names from a file (one per line).

        Args:
            file_path: Path to file containing package names

        Returns:
            List of package names
        """
        packages = []
        try:
            with open(file_path, "r") as f:
                packages = [
                    line.strip()
                    for line in f
                    if line.strip() and not line.startswith("#")
                ]
            print(f"Loaded {len(packages)} packages from {file_path}")
            return packages
        except FileNotFoundError:
            print(f"Error: File not found: {file_path}")
            return []


def main():
    parser = argparse.ArgumentParser(
        description="Download RPM packages to a local directory",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download specific packages using dnf (on Linux)
  python download_rpms.py -o ./rpms nginx zsh curl

  # Download packages from a file
  python download_rpms.py -o ./rpms -f packages.txt

  # Download from direct URLs
  python download_rpms.py -o ./rpms --urls https://example.com/nginx-1.0.rpm

  # Specify different repository
  python download_rpms.py -o ./rpms -r centos -v 8 nginx
        """,
    )

    parser.add_argument(
        "-o", "--output", default="./rpms", help="Output directory (default: ./rpms)"
    )
    parser.add_argument(
        "-r",
        "--repo",
        default="fedora",
        choices=["fedora", "centos", "almalinux"],
        help="Repository to download from (default: fedora)",
    )
    parser.add_argument(
        "-v", "--version", default="38", help="Distribution version (default: 38)"
    )
    parser.add_argument(
        "-a", "--arch", default="x86_64", help="Architecture (default: x86_64)"
    )
    parser.add_argument(
        "-f", "--file", help="File containing list of packages (one per line)"
    )
    parser.add_argument("--urls", nargs="+", help="Download from direct RPM URLs")
    parser.add_argument("packages", nargs="*", help="Package names to download")
    parser.add_argument(
        "-l", "--list", action="store_true", help="List downloaded packages"
    )

    args = parser.parse_args()

    # Initialize downloader
    downloader = RPMDownloader(
        output_dir=args.output, repo=args.repo, version=args.version, arch=args.arch
    )

    # List existing packages if requested
    if args.list:
        downloader.list_downloaded_packages()
        return 0

    # Collect all packages to download
    all_packages = list(args.packages) if args.packages else []

    if args.file:
        all_packages.extend(downloader.read_package_list(args.file))

    # Download from URLs if provided
    if args.urls:
        count = downloader.download_from_urls(args.urls)
        print(f"\nSuccessfully downloaded {count}/{len(args.urls)} packages from URLs")
        return 0

    # Download packages using system package manager
    if all_packages:
        print(f"\nDownloading {len(all_packages)} packages...")
        print(f"Repository: {args.repo} v{args.version} ({args.arch})")
        print(f"Packages: {', '.join(all_packages)}\n")

        # Try dnf first, then yum
        success = downloader.download_with_dnf(all_packages)
        if not success:
            print("\nTrying yum...")
            success = downloader.download_with_yum(all_packages)

        if success:
            downloader.list_downloaded_packages()
            return 0
        else:
            print("\nError: Could not download packages.")
            print("This script requires dnf or yum to be installed on a Linux system.")
            return 1
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
