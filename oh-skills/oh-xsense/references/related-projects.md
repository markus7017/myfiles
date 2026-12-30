# Other X-Sense implementations (surveyed on GitHub 2026-12-30, READMEs skimmed, none tested)

| Project | Platform | Access | Worth knowing |
|---|---|---|---|
| Jarnsen/ha-xsense-component_test (Apache-2.0) | Home Assistant | cloud + local MQTT | most complete model list and shadow rules |
| theosnel/python-xsense, javaDevJT/ha-xsense-home | Python, HA | cloud | client library base |
| guim31/gladys-xsense (Apache-2.0) | Gladys | cloud, AWS IoT MQTT push + 5 min poll | live alarm push; tested only against a simulated cloud |
| arteck/ioBroker.xsense (MIT) | ioBroker | cloud + MQTT | arm mode via `2nd_appmode`, confirmed by `2nd_safemode` |
| mathewbeall/hubitat-xsense-integration (Apache-2.0) | Hubitat | cloud shadow poll, default 5 min | SWS51 and temperature children |
| dauran/mcp-xsense (MIT) | MCP server | cloud | `docs/xsense-api.md`: history bizCodes |
| Meyblaubaer/com.xsense.svenm | Homey | cloud | battery state synced through shadows |
| mbe81/homey-xsense, Darklance-nl/homebridge-xsense-local, knobby888/homebridge-x-sense-local | Homey, Homebridge | local MQTT | read-only |
| Manemm2103/ioBroker.xsense-mqtt (MIT) | ioBroker | local, embedded broker | no X-Sense account needed |
| jogiesp/XSense_IoBroker, steuerbar/SymconXSense (da8ter/x-sense-mqtt), cschnidr/openhab-xsense-mqtt | ioBroker, Symcon, openHAB | local MQTT | openHAB works today with the MQTT binding alone |
| inventor7777/ESPHome-X-Sense-XS01-WX (MIT) | ESPHome | hardware mod, UART | XS01-WX only, not relevant for the binding |
| SirDocBrown/openhab-binding-xsense | openHAB | cloud | tester and co-developer of this binding |

## History endpoints (mcp-xsense doc, not verified by us)

| bizCode | Data |
|---|---|
| 104001 / 104007 | daily events of a house / of a station or device |
| 104011 | thermo-hygrometer readings per minute, about one year |
| 104009, 104010, 104014, 104015 | CO ppm history |

The event history may catch an alarm that starts and clears between two polls.

API notes: https://github.com/dauran/mcp-xsense/blob/main/docs/xsense-api.md (MIT). Use it as a document only; do not install the MCP server, all its tools need a live login.
