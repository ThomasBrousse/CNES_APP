import os
import sys
import subprocess
import shutil
from pathlib import Path


class DocService:
    """
    Script pour manager de la documentation Sphinx :
        -Installer lib/extensions
        -Build HTML (Doc disponible à : docs\_build\html\index.html)

    Exemple de commande shell : python doc_service.py open
    Available commands : python doc_service.py {build, clean, update, open, install}
    """

    def __init__(self, project_root=None):
        if project_root is None:
            # Get the project root (CNES_APP directory)
            self.project_root = Path(__file__).parent.parent.parent
        else:
            self.project_root = Path(project_root)

        self.docs_dir = self.project_root / "docs"
        self.source_dir = self.docs_dir
        self.build_dir = self.docs_dir / "_build"
        self.html_dir = self.build_dir / "html"

    def check_sphinx_installation(self):
        """
        Check si Sphinx est installé et disponile

        Returns:
            (bool) : True si Sphinx est installé, False sinon
        """
        try:
            result = subprocess.run([sys.executable, "-c", "import sphinx; print(sphinx.__version__)"], 
                                  capture_output=True, text=True, check=True)
            version = result.stdout.strip()
            print(f"Sphinx version {version} is installed.")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("Sphinx is not installed or not accessible.")
            return False

    def install_sphinx(self):
        """
        Installe Sphinx et les extensions requises
        """
        packages = ["sphinx", "sphinx-rtd-theme", "sphinx-autodoc"]
        try:
            print("Installing Sphinx and extensions...")
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages)
            print("Sphinx installation completed successfully.")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Failed to install Sphinx: {e}")
            return False

    def build_html(self):
        """
        Construit la doc HTML en utilisant sphinx-build

        Returns:
            (bool) : True si la construction réussit, False sinon
        """
        if not self.check_sphinx_installation():
            print("Sphinx is not available. Please install it first.")
            return False

        if not self.docs_dir.exists():
            print(f"Documentation directory {self.docs_dir} does not exist.")
            return False

        try:
            # Use sphinx-build command
            cmd = [
                sys.executable, "-m", "sphinx",
                "-b", "html",  # builder
                "-E",  # don't use a saved environment
                str(self.source_dir),  # source directory
                str(self.html_dir)  # output directory
            ]

            print(f"Building documentation from {self.source_dir} to {self.html_dir}...")
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                print("Documentation built successfully!")
                print(f"HTML files generated in: {self.html_dir}")
                return True
            else:
                print("Failed to build documentation:")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                return False

        except Exception as e:
            print(f"Error building documentation: {e}")
            return False

    def clean_build(self):
        """
        Clean _build directory
        """
        if self.build_dir.exists():
            try:
                shutil.rmtree(self.build_dir)
                print(f"Cleaned build directory: {self.build_dir}")
                return True
            except Exception as e:
                print(f"Failed to clean build directory: {e}")
                return False
        else:
            print("Build directory does not exist, nothing to clean.")
            return True

    def update_docs(self):
        """
        Clean + build
        """
        print("Updating documentation...")
        if self.clean_build():
            return self.build_html()
        return False

    def open_docs(self):
        """
        Ouvre la doc construite HTML dans le navigateur par défaut
        Doc HTML disponible : docs\_build\html\index.html

        Returns:
            (bool) : True si l'ouverture réussit, False sinon
        """
        index_file = self.html_dir / "index.html"
        if index_file.exists():
            try:
                if os.name == 'nt':  # Windows
                    os.startfile(str(index_file))
                elif os.name == 'posix':  # macOS, Linux
                    subprocess.run(['xdg-open', str(index_file)])
                else:
                    print(f"Please open {index_file} in your web browser.")
                return True
            except Exception as e:
                print(f"Failed to open documentation: {e}")
                return False
        else:
            print(f"Documentation index file not found: {index_file}")
            print("Please build the documentation first.")
            return False

def main():
    """
    Appels des fonctions par le terminal
    Commands :
        "build", "clean", "update", "open", "install"
    """
    import argparse

    parser = argparse.ArgumentParser(description="CNES_APP Documentation Service")
    parser.add_argument("action", choices=["build", "clean", "update", "open", "install"],
                       help="Action to perform")
    parser.add_argument("--port", type=int, default=8000,
                       help="Port for serving documentation (default: 8000)")

    args = parser.parse_args()

    doc_service = DocService()

    if args.action == "install":
        success = doc_service.install_sphinx()
    elif args.action == "build":
        success = doc_service.build_html()
    elif args.action == "clean":
        success = doc_service.clean_build()
    elif args.action == "update":
        success = doc_service.update_docs()
    elif args.action == "open":
        success = doc_service.open_docs()

    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
