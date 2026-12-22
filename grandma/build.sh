cat head.txt engine.txt sets.txt ep[1-6].txt drive.txt | grep -v '^CHAR.default;$' | sed 's/^CHAR.default; //' > site/anim.js && node --check --input-type=module < site/anim.js
