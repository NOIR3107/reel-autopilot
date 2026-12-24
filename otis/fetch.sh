# fetch.sh <outdir> <run id>: wait for a cloud render and collect its frames
cd /home/claude/reel-autopilot; mkdir -p "$1"
for k in $(seq 1 56); do s=$(gh api repos/NOIR3107/reel-autopilot/actions/runs/$2 -q '.status+" "+(.conclusion//"")'); case "$s" in completed*) break;; esac; sleep 10; done; echo "$s"
case "$s" in completed*) for p in $(seq 0 19); do git fetch -q --depth 1 origin blender-otis-${3:-scene2-0}-$p 2>/dev/null && git archive FETCH_HEAD | tar x -C "$1"; done; ls "$1"/*.jpg | wc -l;; esac
