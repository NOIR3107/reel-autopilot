set -e
pip install -q shapely opencv-python-headless
git clone -q --depth 1 -b assets-bridge "https://github.com/${GITHUB_REPOSITORY}.git" "$RUNNER_TEMP/tex"
echo "TEX=$RUNNER_TEMP/tex" >> "$GITHUB_ENV"
