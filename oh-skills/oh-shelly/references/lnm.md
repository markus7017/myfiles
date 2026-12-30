# Shelly LNM Integration

<!-- KEYWORDS: LNM, Local Network Messaging, UDP Multicast, ShellyLnmReceiver, Shelly2LnmStatusPayload, lnmEnabled, lnmMulticastAddress, lnmPort, findThingByDeviceName, onLnmStatus, mapLnmToStatus, SL magic, 0x53 0x4C, BACK-045, wire protocol, 239.1.1.1, payload_type, header parse, multicast socket, dynamic components -->

_Entwicklungsreferenz — Stand: Juni 2026, re-verifiziert 2026-07-20_

**Status: BACK-045 · nicht implementieren bis LNM aus Preview-Status entlassen wird.**

**2026-07-20 Update:** Firmware 2.0.0 ist seit 2026-07-13 stable (siehe `knowledge-fw2.md`) — das
ist **nicht** mehr der Blocker. Der Blocker ist ausschließlich das **LNM Wire Protocol selbst**,
das laut offizieller Doku weiterhin explizit als "not yet stable and may change in future firmware
updates" gekennzeichnet ist (verifiziert per Fetch von
`https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/LNM/` am 2026-07-20). Hold-Grund bleibt
also bestehen, aber aus einem präziseren Grund als ursprünglich notiert.

**Wire-Format gegenverifiziert (2026-07-20):** Der unten dokumentierte 12-Byte-Header (2-Byte
`payload_len` + 2-Byte `meta_len` + 4-Byte `reserved`) wurde gegen die offizielle Doku bestätigt und
ist korrekt. Ein im Umlauf befindlicher, nicht-offizieller "reverse-engineered" Spec-Text (vermutlich
KI-generiert, unklare Quelle) behauptet stattdessen ein 4-Byte `payload_len`-Feld direkt nach einem
generischen "Flags"-Byte — das ist **falsch** und wurde verworfen. Nicht-offizielle LNM-Specs ohne
Link auf `shelly-api-docs.shelly.cloud` grundsätzlich nicht ungeprüft übernehmen.

---

## 1. Protokoll-Grundlagen

### Was ist LNM?

Local Network Messaging (LNM) ist ein UDP-Multicast-basierter Statuspush-Mechanismus für Shelly Gen2/3/4-Geräte. Es ist Teil der **Dynamic Components**-API und aktuell im **Preview-Status** (Wire Protocol noch nicht stabil).

Dokumentation: `https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/LNM/`

### Abgrenzung zu anderen Transportwegen

| Transport | Generation | Protokoll | Richtung | Status |
|---|---|---|---|---|
| CoIoT | Gen1 | CoAP/UDP Multicast | Device → Listener | Stabil |
| WebSocket (inbound) | Gen2+ | JSON-RPC/TCP | Bidirektional | Stabil |
| WebSocket (outbound) | Gen2+ | JSON-RPC/TCP | Device-initiated | Stabil |
| MQTT | Gen1+Gen2+ | MQTT | Bidirektional | Stabil |
| UDP-RPC | Gen2+ | JSON/UDP Unicast | Bidirektional | Stabil, default off |
| **LNM** | **Gen2+** | **JSON/UDP Multicast** | **Device → Listener** | **Preview** |

### Unterschied UDP-RPC vs. LNM

UDP-RPC ermöglicht RPC-Calls via Unicast-Datagrams; LNM ist ein eigenständiges Multicast-Publish-System für Device-to-Listener-Szenarien. Beides ist separat konfigurierbar und schließt sich nicht gegenseitig aus.

---

## 2. Wire Protocol

### UDP-Datagramm-Struktur

Jedes Datagramm besteht aus einem **12-Byte Binary Header** (little-endian, packed) gefolgt vom JSON-Payload:

| Offset | Größe | Feld | Wert / Beschreibung |
|---|---|---|---|
| 0–1 | 2 Bytes | `magic` | `0x53 0x4C` = `"SL"` — Pflicht-Erkennungsmerkmal |
| 2 | 1 Byte | `version` | Protokollversion, aktuell `0` |
| 3 | 1 Byte | `payload_type` | `1` = status/event |
| 4–5 | 2 Bytes | `payload_len` | Länge des JSON-Payloads in Bytes (little-endian) |
| 6–7 | 2 Bytes | `meta_len` | Reserviert, aktuell `0` |
| 8–11 | 4 Bytes | `reserved` | Für zukünftige Nutzung |
| 12–N | `payload_len` Bytes | JSON | Geräte-Status als JSON |

### Header-Parsing (Java)

```java
private boolean parseHeader(byte[] data, int len) {
    if (len < 12) return false;
    if (data[0] != 0x53 || data[1] != 0x4C) return false; // kein "SL" Magic
    int version = data[2] & 0xFF;
    int payloadType = data[3] & 0xFF;
    if (payloadType != 1) return false; // nur status/event
    int payloadLen = (data[4] & 0xFF) | ((data[5] & 0xFF) << 8);
    if (12 + payloadLen > len) return false;
    // meta_len (6-7) und reserved (8-11) ignorieren
    return true;
}

private String extractJson(byte[] data) {
    int payloadLen = (data[4] & 0xFF) | ((data[5] & 0xFF) << 8);
    return new String(data, 12, payloadLen, StandardCharsets.UTF_8);
}
```

### Einschränkungen

- **Steuerung nur fire-and-forget** — Status ist Device → Listener; seit der aktuellen API gibt es `LNM.Call` (RPC-Notification an die Multicast-Gruppe, braucht `rpc_enable: true` auf den Empfängern, keine Antwort). Für openHAB bleibt LNM ein Status-Eingang (MCP-verifiziert 2026-12-29)
- **L2-Scope** — UDP Multicast überquert keine Router-Grenzen; bei VLAN-Trennung kein LNM
- **Sparse Payload** — nur die in `tx.components` konfigurierten Komponenten werden gesendet; kein vollständiges `Shelly.GetStatus`
- **Preview** — Wire Protocol kann sich in künftigen FW-Updates ändern

---

## 3. Device-seitige Konfiguration

LNM wird per RPC am Gerät konfiguriert — **kein Auto-Setup** wie CoIoT:

```json
// LNM.Create — einmalig, config.addr ist Pflicht, gibt id (200..299) zurück
{ "method": "LNM.Create", "params": { "config": { "addr": "239.1.1.1:3333" } } }

// LNM.SetConfig — Multicast-Adresse, TX-Komponenten, RX aktivieren
{
  "method": "LNM.SetConfig",
  "params": {
    "id": 200,
    "config": {
      "addr": "239.1.1.1:3333",
      "tx": {
        "enable": true,
        "components": ["switch:0", "em1:0"]
      },
      "rx": { "enable": true }
    }
  }
}
```

Unterstützte TX-Komponenten laut Shelly-Docs: `switch`, `cover`, `input`, `light`, `pm1`, `em1`, `em`.

---

## 4. Architektur-Integration ins oh-shelly Binding

### Strukturelle Analogie zu Gen1-CoAP

| Gen1 (CoAP) | Gen2+ (LNM, neu) |
|---|---|
| `Shelly1CoapServer` — OSGi-Singleton | `ShellyLnmReceiver` — OSGi-Singleton |
| `Shelly1CoapHandler` — per-Device | Registrierung via `ShellyThingTable` |
| Managed von `ShellyHandlerFactory` | Managed von `ShellyHandlerFactory` |
| UDP Port 5683, Multicast | UDP Multicast (konfig., Default `239.1.1.1:3333`) |

### Package-Zuordnung

```
internal/
└── api2/
    ├── Shelly2ApiRpc.java          (bestehend — neuer Entry Point onLnmStatus())
    ├── Shelly2RpcSocket.java       (bestehend — unverändert)
    └── ShellyLnmReceiver.java      (neu — OSGi-Singleton)
```

### Update Flow

```
LNM UDP Multicast  → ShellyLnmReceiver
                        → Header-Parse (12-Byte Binary)
                        → JSON-Deserialize → Shelly2LnmStatusPayload
                        → ShellyThingTable.findThingByDeviceName()
                        → Shelly2ApiRpc.onLnmStatus()
                        → mapLnmToStatus()
                        → ShellyComponents → updateState()   ← identisch zu WS-Pfad

WebSocket Push     → Shelly2RpcSocket → Shelly2ApiRpc.onNotifyStatus()   (bestehend)
Polling (60s)      → Shelly2ApiRpc.getDeviceStatus()                      (bestehend)
```

LNM **ergänzt** — ersetzt nicht. Fallback auf WebSocket und Polling bleibt aktiv.

---

## 5. Neue Klasse: `ShellyLnmReceiver`

### Verantwortlichkeiten

1. MulticastSocket auf konfigurierter Gruppe öffnen
2. Receive-Loop (eigener Thread oder Executor)
3. 12-Byte Header validieren (`"SL"` Magic + `payload_type=1`)
4. JSON deserialisieren → `Shelly2LnmStatusPayload`
5. Device-Name → `ShellyThingTable.findThingByDeviceName()` → `Shelly2ApiRpc.onLnmStatus()`

### Skeleton

```java
@NonNullByDefault
public class ShellyLnmReceiver {
    private static final String LNM_MAGIC = "SL";
    private static final int    HEADER_SIZE = 12;
    private static final int    PAYLOAD_TYPE_STATUS = 1;

    private final ShellyThingTable thingTable;
    private final Gson gson = new Gson();

    private @Nullable MulticastSocket socket;
    private @Nullable Thread receiveThread;

    public ShellyLnmReceiver(ShellyThingTable thingTable) {
        this.thingTable = thingTable;
    }

    public void start(String multicastAddress, int port) throws IOException {
        InetAddress group = InetAddress.getByName(multicastAddress);
        socket = new MulticastSocket(port);
        socket.joinGroup(group);
        receiveThread = new Thread(this::receiveLoop, "shelly-lnm-receiver");
        receiveThread.setDaemon(true);
        receiveThread.start();
    }

    public void stop() {
        MulticastSocket s = socket;
        if (s != null) { s.close(); socket = null; }
    }

    private void receiveLoop() {
        byte[] buf = new byte[4096];
        while (!Thread.currentThread().isInterrupted()) {
            DatagramPacket packet = new DatagramPacket(buf, buf.length);
            try {
                Objects.requireNonNull(socket).receive(packet);
                dispatch(packet.getData(), packet.getLength());
            } catch (IOException e) {
                if (socket != null) { /* log error */ }
                break;
            }
        }
    }

    private void dispatch(byte[] data, int len) {
        if (!isValidHeader(data, len)) return;
        int payloadLen = (data[4] & 0xFF) | ((data[5] & 0xFF) << 8);
        String json = new String(data, HEADER_SIZE, payloadLen, StandardCharsets.UTF_8);
        Shelly2LnmStatusPayload payload = gson.fromJson(json, Shelly2LnmStatusPayload.class);
        if (payload == null || payload.device == null) return;

        ShellyBaseHandler handler = thingTable.findThingByDeviceName(payload.device);
        if (handler != null && handler.getApi() instanceof Shelly2ApiRpc rpc) {
            rpc.onLnmStatus(payload);
        }
    }

    private boolean isValidHeader(byte[] data, int len) {
        if (len < HEADER_SIZE) return false;
        if (data[0] != 0x53 || data[1] != 0x4C) return false; // "SL"
        return (data[3] & 0xFF) == PAYLOAD_TYPE_STATUS;
    }
}
```

---

## 6. Neues DTO in `Shelly2ApiJsonDTO`

Static inner class — Binding-Konvention: kein eigenes DTO-File.

```java
// in Shelly2ApiJsonDTO
public static class Shelly2LnmStatusPayload {
    @SerializedName("device") public @Nullable String device; // z.B. "shellypro4pm-f008d1d8"
    @SerializedName("ts")     public @Nullable Double ts;
    // Komponenten — sparse, nur konfigurierte TX-Komponenten vorhanden
    @SerializedName("switch") public @Nullable List<Shelly2RelayStatus>  switches;
    @SerializedName("cover")  public @Nullable List<Shelly2CoverStatus>  covers;
    @SerializedName("em1")    public @Nullable List<Shelly2Em1Status>    em1;
    @SerializedName("pm1")    public @Nullable List<Shelly2SmMeterStatus> pm1;
    // Weitere Komponenten bei Bedarf ergänzen
}
```

**Null-Safety:** Alle Felder `@Nullable`. Beim Mapping nach `ShellySettingsStatus` nur vorhandene Felder schreiben — niemals `0` für `null` (überschreibt gecachten Kanalzustand).

---

## 7. Integration in `Shelly2ApiRpc`

### Neuer Entry Point

```java
// in Shelly2ApiRpc
public void onLnmStatus(Shelly2LnmStatusPayload payload) {
    ShellySettingsStatus status = mapLnmToStatus(payload);
    handler.updateDeviceStatus(status);
}

private ShellySettingsStatus mapLnmToStatus(Shelly2LnmStatusPayload payload) {
    ShellySettingsStatus status = new ShellySettingsStatus();
    // Nur vorhandene Felder mappen — null bleibt null
    if (payload.switches != null) {
        // map switches → status.relays
    }
    if (payload.em1 != null) {
        // map em1 → status.emeters
    }
    return status;
}
```

Der `ShellyChannelCache` dedupliziert automatisch — bei stabilen Werten kein `updateState()`.

---

## 8. Erweiterung `ShellyThingTable`

Aktuell nur IP-basierte Lookups. Neuer Lookup nach Device-Name (aus `ShellyDeviceProfile.hostname` oder `ShellyApiConfiguration`):

```java
// in ShellyThingTable
public @Nullable ShellyBaseHandler findThingByDeviceName(String deviceName) {
    for (ShellyBaseHandler handler : handlers.values()) {
        if (deviceName.equals(handler.getProfile().hostname)) {
            return handler;
        }
    }
    return null;
}
```

---

## 9. Konfiguration in `ShellyBindingConfiguration`

```java
// Neue optionale Felder in ShellyBindingConfiguration
public boolean lnmEnabled          = false;          // default off (Preview-Status)
public String  lnmMulticastAddress = "239.1.1.1";
public int     lnmPort             = 3333;
```

`ShellyHandlerFactory` startet/stoppt `ShellyLnmReceiver` analog zu `Shelly1CoapServer`.

---

## 10. `ShellyHandlerFactory` — Lifecycle

```java
// in ShellyHandlerFactory
private @Nullable ShellyLnmReceiver lnmReceiver;

@Activate
protected void activate(ShellyBindingConfiguration config) {
    // ... bestehender Code ...
    if (config.lnmEnabled) {
        lnmReceiver = new ShellyLnmReceiver(thingTable);
        lnmReceiver.start(config.lnmMulticastAddress, config.lnmPort);
    }
}

@Deactivate
protected void deactivate() {
    ShellyLnmReceiver r = lnmReceiver;
    if (r != null) { r.stop(); lnmReceiver = null; }
    // ... bestehender Teardown ...
}
```

---

## 11. Offene Punkte & Risiken

| Punkt | Bewertung | Maßnahme |
|---|---|---|
| Wire Protocol stabil? | ❌ Preview — kann sich ändern | `ShellyLnmReceiver` isoliert → Änderungskosten lokal |
| Device-seitige LNM-Konfiguration | Manuell oder via Binding-Bootstrap-RPC | Zukünftig: `Shelly2ApiRpc.configureLnm()` |
| Multicast über VLANs | ❌ Nicht möglich | Dokumentieren; bei VLAN → kein LNM |
| `findThingByDeviceName()` fehlt | Kleine Erweiterung `ShellyThingTable` | Siehe §8 |
| Sparse DTO → null-Safety | Bereits durch `ShellyUtils.getBool/getDouble` abgedeckt | Null-Guard beim Mapping |
| `Shelly2LnmStatusPayload` unvollständig | TX-Komponenten werden erweitert | DTO additiv erweitern wenn neue Komponenten in LNM-Docs erscheinen |
| Thread-Lifecycle | MulticastSocket blockiert | Daemon-Thread + `socket.close()` im `stop()` |

---

## 12. Implementierungsempfehlung

**Jetzt noch nicht mergen** — Preview-Status mit explizit instabilem Wire Protocol ist zu riskant für Mainline.

**Empfohlene Vorgehensweise:**

1. Branch `shelly_lnm` anlegen (lokal, kein PR)
2. `ShellyLnmReceiver` + DTO + `findThingByDeviceName()` implementieren
3. Opt-in via `lnmEnabled=false` — kein Impact auf bestehende Geräte
4. Wenn Shelly LNM aus Preview-Status entlässt → PR vorbereiten
5. Bis dahin: WebSocket (primär) + Polling (Fallback) für Gen2+ ausreichend

---

## 13. Referenzen

| Ressource | URL |
|---|---|
| Shelly LNM API Docs | `https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/LNM/` |
| Gen2 RPC Channels | `https://shelly-api-docs.shelly.cloud/gen2/General/RPCChannels/` |
| Gen2 RPC Protocol | `https://shelly-api-docs.shelly.cloud/gen2/General/RPCProtocol/` |
| Dynamic Components Übersicht | `https://shelly-api-docs.shelly.cloud/gen2/DynamicComponents/` |
| oh-shelly Skill — Architektur | `architecture.md` |
| oh-shelly Skill — Gen2 API | `api-gen2.md` |
