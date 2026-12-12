#!/bin/bash
# core < 5.3.0.M6 only knows <tag> inside <tags>
for f in "$1"/bundles/org.openhab.binding.shelly/src/main/resources/OH-INF/thing/*.xml; do
  sed -E -i '' 's#<(point|property)>([^<]*)</(point|property)>#<tag>\2</tag>#g' "$f"
done
grep -rcE '<(point|property)>' "$1"/bundles/org.openhab.binding.shelly/src/main/resources/OH-INF/thing | grep -v ':0$' || echo "no new-style tags left"
