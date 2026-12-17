# Runs tools/cv/cv of the ecosys repository on alex.yaml (a made-up person) and on copies with one change each.
# From the root of ecosys:  bash try_it.sh /path/to/this/folder   -> with the tool at commit 8bb4c74: try_it.expected
# (before the fix); at 5c2cb98: try_after.expected (after the fix).
src=$1; tmp=$(mktemp -d)
run() { echo "\$ cv $1 $2"; shift; f=$1; shift; python3 tools/cv/cv "$@" --profile "$tmp/$f" 2>&1 | expand -t 17,25; }
cp "$src/alex.yaml" "$tmp/alex.yaml"
add() { sed "s/^variants:/notes: \"$1\"\nvariants:/" "$src/alex.yaml" > "$tmp/$2"; }
add "Saved 50 hours a week" loose.yaml
add "Served 5k users" short.yaml
add "Answers in 40ms" unit.yaml
add "Managed a team of twelve" words.yaml
sed 's/ach-acme-jobs\]}/ach-acme-old]}/' "$src/alex.yaml" > "$tmp/retired.yaml"
sed 's/Runs 12 pipelines/Runs 900 pipelines/' "$src/alex.yaml" > "$tmp/false.yaml"
sed 's/Runs 12 pipelines a day/Served 5k users/' "$src/alex.yaml" > "$tmp/fact5k.yaml"
run check alex.yaml check; run audit alex.yaml audit --variant data; echo
run check loose.yaml check; run check retired.yaml check; echo
run check short.yaml check; run check unit.yaml check; echo
run audit fact5k.yaml audit --variant data; echo
run check false.yaml check; echo
run check words.yaml check
rm -r "$tmp"
