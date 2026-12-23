#!/usr/bin/env bash
# Fetches the public inputs at the exact versions used, into sources/ (not committed).
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p sources; cd sources
get() { # repo commit file target
  local d="_$(basename "$1")"
  [ -d "$d" ] || git clone -q --filter=blob:none --no-checkout "https://github.com/$1" "$d"
  git -C "$d" cat-file -e "$2^{commit}" 2>/dev/null || git -C "$d" fetch -q --depth 1 origin "$2"
  git -C "$d" show "$2:$3" > "$4"
}
R=emollick/onet-tasks; V=9faa5f657fbe597959ca49daaea811200990ec55
get $R $V data/jobs.csv jobs.csv
get $R $V data/onet_tasks.csv onet_tasks.csv
get $R $V data/assignments.csv assignments.csv
get $R $V analysis/results/typical_lines.csv typical_lines.csv
get plotly/datasets 0c447c47b757ad74edecab31f0d72f849d2e67c2 job-automation-probability.csv frey_osborne.csv
get theodorewright11/ai-workforce-exposure-dataset-construction-public 12ff0881888680f0f42b5ea9e9a8284c512fb139 data/oews_national_2015.csv oews_2015.csv
get theodorewright11/ai-workforce-exposure-dataset-construction-public 12ff0881888680f0f42b5ea9e9a8284c512fb139 data/oews_national_2025.csv oews_2025.csv
get Contrite42/us-wage-data-2024 6f747e8981dbf849d8704fa7011c1ee8adc1a614 us_wages_by_occupation_national_2024.csv oews_2024.csv
get theis188/us-jobs-data c8d6ade6f007f5b3d546d6b4857b160fdd0405ce soc_2010_to_2018_crosswalk.xlsx soc_2010_to_2018.xlsx
if [ ! -f robot_exposure_tasks.csv ]; then
  echo "Download robot_exposure_tasks.csv (95 MB) by hand into sources/ from:"
  echo "https://huggingface.co/datasets/Anthropic/EconomicIndex/tree/main/robot_exposure"
fi
