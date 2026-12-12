#!/bin/sh
set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
app_bundle=/Applications/建立门派.app/Wrapper/ProductName.app
output="$project_root/.research-cache/cpp2il-isil"
declarations="$project_root/.research-cache/cpp2il-output"

sh "$project_root/scripts/run_cpp2il.sh" \
  --force-binary-path="$app_bundle/Frameworks/UnityFramework.framework/UnityFramework" \
  --force-metadata-path="$app_bundle/Data/Managed/Metadata/global-metadata.dat" \
  --force-unity-version=2022.3.62f3 \
  --output-as=diffable-cs \
  --output-to="$declarations" \
  --low-memory-mode

sh "$project_root/scripts/run_cpp2il.sh" \
  --force-binary-path="$app_bundle/Frameworks/UnityFramework.framework/UnityFramework" \
  --force-metadata-path="$app_bundle/Data/Managed/Metadata/global-metadata.dat" \
  --force-unity-version=2022.3.62f3 \
  --output-as=isil \
  --output-to="$output" \
  --low-memory-mode

python3 "$project_root/scripts/extract_static_game_data.py"

"$project_root/scripts/py" "$project_root/scripts/extract_person_growth_evidence.py" \
  --cpp2il-output "$output" \
  --declarations-output "$declarations"
