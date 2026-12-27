#!/bin/bash
# ship.sh <slug>: pack the reel's scans on branch assets-<slug>, copy the reel into the project, commit and push. Then start blender.yml with dir=stories/<slug> script=shots.py.
set -e; S=$1; D=/home/claude/stories/$S; R=/home/claude/reel-autopilot; T=/home/claude/pack-$S; cd /home/claude/tex; L=()
for a in $(cat $D/assets.txt) $(grep -oh "'[a-z0-9_]*'" /dev/null) ; do r=$(grep -F " $a" INDEX | head -1 | cut -d' ' -f1); [ -n "$r" ] || { echo "unknown asset $a"; exit 1; }; L+=("$r/$a"); done
mkdir -p $T; tar cf - "${L[@]}" | tar xf - -C $T; cd $T; echo 'Free CC0 scans from Poly Haven (polyhaven.com).' > README.md; [ -d .git ] || git init -q -b tex; git add -A; git -c user.name=reel-bot -c user.email=reel-bot@users.noreply.github.com commit -qm "scans for $S" || true; du -sh . | cut -f1; git push -qf "$(git -C $R remote get-url origin)" tex:assets-$S
printf '# cloud machines: scans and the extra python package\nset -e\npip install -q shapely scipy\ngit clone -q --depth 1 -b assets-%s "https://github.com/${GITHUB_REPOSITORY}.git" "$RUNNER_TEMP/tex"\necho "TEX=$RUNNER_TEMP/tex" >> "$GITHUB_ENV"\n' $S > $D/prepare.sh
mkdir -p $R/stories/$S; cd $D; tar cf - --exclude='./[a-z][0-9]*' --exclude='./f' --exclude='./send' --exclude='*.wav' . | tar xf - -C $R/stories/$S; mkdir -p $R/stories/kit; cp /home/claude/stories/kit/*.* $R/stories/kit/
