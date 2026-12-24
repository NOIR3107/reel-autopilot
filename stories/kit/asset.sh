#!/bin/bash
# asset.sh list <word>            find free scanned things (models, textures, skies) whose name contains <word>
# asset.sh get <name>/<1k|2k> ... download them into /home/claude/tex   (skies: get <name>/<name>_2k.hdr)
cd /home/claude/tex; [ -f INDEX ] || for r in polyhaven-*/; do git -C $r ls-tree -r --name-only HEAD | cut -d/ -f1,2 | sort -u | grep -v '^\.\|README\|LICENSE\|MANIFEST\|previews' | sed "s#^#${r%/} #"; done > INDEX
if [ "$1" = list ]; then shift; grep -i "$1" INDEX | awk '{print $1, $2}' | sort -u | head -${2:-60}; exit; fi
shift; for a in "$@"; do r=$(grep -F " $a" INDEX | head -1 | cut -d' ' -f1); [ -z "$r" ] && { echo "NOT FOUND $a"; continue; }; for k in 1 2 3 4 5; do git -C $r checkout -q HEAD -- "$a" && break; sleep 3; done; du -sh $r/$a | cut -f1 | sed "s#\$# $r/$a#"; done
