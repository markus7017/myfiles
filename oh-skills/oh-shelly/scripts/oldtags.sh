#!/bin/bash
# core < 5.3.0.M6 only knows <tag> inside <tags>; perl -i works the same on macOS and GNU/Linux
for f in "$1"/bundles/org.openhab.binding.shelly/src/main/resources/OH-INF/thing/*.xml; do
  perl -pi -e 's#<(point|property)>([^<]*)</(point|property)>#<tag>$2</tag>#g' "$f"
done
grep -rcE '<(point|property)>' "$1"/bundles/org.openhab.binding.shelly/src/main/resources/OH-INF/thing | grep -v ':0$' || echo "no new-style tags left"
