# cloud machines: fetch the scanned materials and the extra python package (called by .github/workflows/blender.yml)
set -e
pip install -q shapely
git clone -q --depth 1 -b assets-bridge "https://github.com/${GITHUB_REPOSITORY}.git" "$RUNNER_TEMP/tex"
echo "TEX=$RUNNER_TEMP/tex" >> "$GITHUB_ENV"
