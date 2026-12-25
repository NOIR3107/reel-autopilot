# cloud machines: scans and the extra python package
set -e
pip install -q shapely
git clone -q --depth 1 -b assets-traffic-light "https://github.com/${GITHUB_REPOSITORY}.git" "$RUNNER_TEMP/tex"
echo "TEX=$RUNNER_TEMP/tex" >> "$GITHUB_ENV"
