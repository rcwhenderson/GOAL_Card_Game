"""Build the double-click app for the system this runs on, in dist/.

Needs: pip install -r requirements.txt pyinstaller
PyInstaller can't build for another system: GitHub does all of them (.github/workflows/build.yml).
"""
import os
import platform
import subprocess
import sys
import tarfile

FOLDER = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(FOLDER, "dist")


def main():
    # Mac apps are folders that look like one file; the others are really a single file
    kind = "--onedir" if sys.platform == "darwin" else "--onefile"
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", kind,
                    "--name", "GOAL",
                    "--osx-bundle-identifier", "io.github.rcwhenderson.goal",
                    "--add-data", f"{os.path.join(FOLDER, 'decks.json')}{os.pathsep}.",
                    "--specpath", os.path.join(FOLDER, "build"),
                    "--workpath", os.path.join(FOLDER, "build"),
                    "--distpath", DIST,
                    os.path.join(FOLDER, "python", "distant", "main_menu.py")], check=True)
    # Windows: GOAL.exe is ready to download. The others need an archive to stay executable.
    if sys.platform == "darwin":
        chip = "AppleSilicon" if platform.machine() == "arm64" else "Intel"
        subprocess.run(["ditto", "-c", "-k", "--keepParent", "GOAL.app", f"GOAL-Mac-{chip}.zip"], cwd=DIST, check=True)
    elif sys.platform == "win32":
        os.replace(os.path.join(DIST, "GOAL.exe"), os.path.join(DIST, "GOAL-Windows.exe"))
    else:
        with tarfile.open(os.path.join(DIST, "GOAL-Linux.tar.gz"), "w:gz") as archive:
            archive.add(os.path.join(DIST, "GOAL"), "GOAL")


if __name__ == "__main__":
    main()
