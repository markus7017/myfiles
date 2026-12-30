# Gen 4 Device API JSON Sample Data

## Gen4 Series

### Shelly 1 G4

#### /shelly

```
{
	"name": "Test - Shelly 1 G4",
	"id": "shelly1g4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4SW-001X16EU",
	"gen": 4,
	"fw_id": "20250214-121709/1.5.99-g4prod1-gc32c24b",
	"ver": "1.5.99-g4prod1",
	"app": "S1G4",
	"auth_en": false,
	"auth_domain": null,
	"matter": true
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": true
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"jstest": {},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"matter": {
		"enable": true
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shelly1g4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shelly1g4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"switch:0": {
		"id": 0,
		"name": null,
		"in_mode": "follow",
		"in_locked": false,
		"initial_state": "match_input",
		"auto_on": false,
		"auto_on_delay": 60.0,
		"auto_off": false,
		"auto_off_delay": 60.0
	},
	"sys": {
		"device": {
			"name": "Test - Shelly 1 G4",
			"mac": "000000000000",
			"fw_id": "20250214-121709/1.5.99-g4prod1-gc32c24b",
			"discoverable": true,
			"eco_mode": true,
			"addon_type": null
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 13
	},
	"wifi": {
		"ap": {
			"ssid": "Shelly1G4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": false
	},
	"jstest": {
		"state": "fail"
	},
	"knx": {},
	"matter": {
		"num_fabrics": 0,
		"commissionable": true
	},
	"mqtt": {
		"connected": false
	},
	"switch:0": {
		"id": 0,
		"source": "WS_in",
		"output": false,
		"temperature": {
			"tC": 38.1,
			"tF": 100.5
		}
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "07:22",
		"unixtime": 1745817775,
		"last_sync_ts": 1745817373,
		"uptime": 411,
		"ram_size": 361552,
		"ram_free": 196368,
		"ram_min_free": 184760,
		"fs_size": 917504,
		"fs_free": 434176,
		"cfg_rev": 13,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {
			"beta": {
				"version": "1.6.0-beta1"
			}
		},
		"alt": {
			"S1G4ZB": {
				"name": "Shelly 1 Gen4",
				"desc": "Shelly 1 with Zigbee",
				"beta": {
					"version": "1.6.0-beta1",
					"build_id": "20250410-085829/1.6.0-beta1-g2554734"
				}
			}
		},
		"reset_reason": 3,
		"utc_offset": 7200
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"rssi": -40
	},
	"ws": {
		"connected": false
	}
}
```

### Shelly 1PM G4

#### /shelly

```
{
	"name": "Test - Shelly 1PM G4",
	"id": "shelly1pmg4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4SW-001P16EU",
	"gen": 4,
	"fw_id": "20250214-121706/1.5.99-g4prod1-gc32c24b",
	"ver": "1.5.99-g4prod1",
	"app": "S1PMG4",
	"auth_en": false,
	"auth_domain": null,
	"matter": true
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": true
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"jstest": {},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"matter": {
		"enable": true
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shelly1pmg4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shelly1pmg4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"switch:0": {
		"id": 0,
		"name": null,
		"in_mode": "follow",
		"in_locked": false,
		"initial_state": "match_input",
		"auto_on": false,
		"auto_on_delay": 60.0,
		"auto_off": false,
		"auto_off_delay": 60.0,
		"power_limit": 4480,
		"voltage_limit": 280,
		"autorecover_voltage_errors": false,
		"current_limit": 16.0,
		"reverse": false
	},
	"sys": {
		"device": {
			"name": "Test - Shelly 1PM G4",
			"mac": "000000000000",
			"fw_id": "20250214-121706/1.5.99-g4prod1-gc32c24b",
			"discoverable": true,
			"eco_mode": false,
			"addon_type": null
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 13
	},
	"wifi": {
		"ap": {
			"ssid": "Shelly1PMG4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": false
	},
	"jstest": {
		"state": "fail"
	},
	"knx": {},
	"matter": {
		"num_fabrics": 0,
		"commissionable": true
	},
	"mqtt": {
		"connected": false
	},
	"switch:0": {
		"id": 0,
		"source": "WS_in",
		"output": false,
		"apower": 0.0,
		"voltage": 235.0,
		"freq": 49.9,
		"current": 0.0,
		"aenergy": {
			"total": 0.0,
			"by_minute": [
				0.0,
				0.0,
				0.0
			],
			"minute_ts": 1745819100
		},
		"ret_aenergy": {
			"total": 0.0,
			"by_minute": [
				0.0,
				0.0,
				0.0
			],
			"minute_ts": 1745819100
		},
		"temperature": {
			"tC": 39.1,
			"tF": 102.3
		}
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "07:45",
		"unixtime": 1745819104,
		"last_sync_ts": 1745818953,
		"uptime": 173,
		"ram_size": 359864,
		"ram_free": 189516,
		"ram_min_free": 176596,
		"fs_size": 917504,
		"fs_free": 434176,
		"cfg_rev": 13,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {
			"beta": {
				"version": "1.6.0-beta1"
			}
		},
		"alt": {
			"S1PMG4ZB": {
				"name": "Shelly 1 PM Gen4",
				"desc": "Shelly 1 PM Gen4 with Zigbee",
				"beta": {
					"version": "1.6.0-beta1",
					"build_id": "20250410-085851/1.6.0-beta1-g2554734"
				}
			}
		},
		"reset_reason": 4,
		"utc_offset": 7200
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"rssi": -49
	},
	"ws": {
		"connected": false
	}
}
```

### Shelly 1 Mini G4

#### /shelly

```
{
	"name": "Test - Shelly 1 Mini G4",
	"id": "shelly1minig4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4SW-001X8EU",
	"gen": 4,
	"fw_id": "20250214-121722/1.5.99-g4prod1-gc32c24b",
	"ver": "1.5.99-g4prod1",
	"app": "Mini1G4",
	"auth_en": false,
	"auth_domain": null,
	"matter": true
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": true
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"jstest": {},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"matter": {
		"enable": true
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shelly1minig4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shelly1minig4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"switch:0": {
		"id": 0,
		"name": null,
		"in_mode": "follow",
		"in_locked": false,
		"initial_state": "match_input",
		"auto_on": false,
		"auto_on_delay": 60.0,
		"auto_off": false,
		"auto_off_delay": 60.0
	},
	"sys": {
		"device": {
			"name": "Test - Shelly 1 Mini G4",
			"mac": "000000000000",
			"fw_id": "20250214-121722/1.5.99-g4prod1-gc32c24b",
			"discoverable": true,
			"eco_mode": true
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 12
	},
	"wifi": {
		"ap": {
			"ssid": "Shelly1MiniG4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": false
	},
	"jstest": {
		"state": "fail"
	},
	"knx": {},
	"matter": {
		"num_fabrics": 0,
		"commissionable": true
	},
	"mqtt": {
		"connected": false
	},
	"switch:0": {
		"id": 0,
		"source": "WS_in",
		"output": false,
		"temperature": {
			"tC": 46.0,
			"tF": 114.8
		}
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "07:58",
		"unixtime": 1745819923,
		"last_sync_ts": 1745819831,
		"uptime": 118,
		"ram_size": 362592,
		"ram_free": 197320,
		"ram_min_free": 184764,
		"fs_size": 917504,
		"fs_free": 442368,
		"cfg_rev": 12,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {
			"beta": {
				"version": "1.6.0-beta1"
			}
		},
		"alt": {
			"Mini1G4ZB": {
				"name": "Shelly Mini 1 Gen4",
				"desc": "Shelly Mini 1 Gen4 with Zigbee",
				"beta": {
					"version": "1.6.0-beta1",
					"build_id": "20250410-085755/1.6.0-beta1-g2554734"
				}
			}
		},
		"reset_reason": 3,
		"utc_offset": 7200
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"rssi": -51
	},
	"ws": {
		"connected": false
	}
}
```

### Shelly 1PM Mini G4

#### /shelly

```
{
	"name": "Test - Shelly 1PM Mini G4",
	"id": "shelly1pmminig4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4SW-001P8EU",
	"gen": 4,
	"fw_id": "20250214-121727/1.5.99-g4prod1-gc32c24b",
	"ver": "1.5.99-g4prod1",
	"app": "Mini1PMG4",
	"auth_en": false,
	"auth_domain": null,
	"matter": true
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": true
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"jstest": {},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"matter": {
		"enable": true
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shelly1pmminig4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shelly1pmminig4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"switch:0": {
		"id": 0,
		"name": null,
		"in_mode": "follow",
		"in_locked": false,
		"initial_state": "match_input",
		"auto_on": false,
		"auto_on_delay": 60.0,
		"auto_off": false,
		"auto_off_delay": 60.0,
		"power_limit": 2240,
		"voltage_limit": 280,
		"autorecover_voltage_errors": false,
		"current_limit": 8.0,
		"reverse": false
	},
	"sys": {
		"device": {
			"name": "Test - Shelly 1PM Mini G4",
			"mac": "000000000000",
			"fw_id": "20250214-121727/1.5.99-g4prod1-gc32c24b",
			"discoverable": true,
			"eco_mode": false
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 12
	},
	"wifi": {
		"ap": {
			"ssid": "Shelly1PMMiniG4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": false
	},
	"jstest": {
		"state": "fail"
	},
	"knx": {},
	"matter": {
		"num_fabrics": 0,
		"commissionable": true
	},
	"mqtt": {
		"connected": false
	},
	"switch:0": {
		"id": 0,
		"source": "WS_in",
		"output": false,
		"apower": 0.0,
		"voltage": 233.1,
		"freq": 49.9,
		"current": 0.0,
		"aenergy": {
			"total": 0.0,
			"by_minute": [
				0.0,
				0.0,
				0.0
			],
			"minute_ts": 1745820240
		},
		"ret_aenergy": {
			"total": 0.0,
			"by_minute": [
				0.0,
				0.0,
				0.0
			],
			"minute_ts": 1745820240
		},
		"temperature": {
			"tC": 49.8,
			"tF": 121.7
		}
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "08:04",
		"unixtime": 1745820287,
		"last_sync_ts": 1745820171,
		"uptime": 143,
		"ram_size": 361216,
		"ram_free": 195876,
		"ram_min_free": 177700,
		"fs_size": 917504,
		"fs_free": 442368,
		"cfg_rev": 12,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {
			"beta": {
				"version": "1.6.0-beta1"
			}
		},
		"alt": {
			"Mini1PMG4ZB": {
				"name": "Shelly Mini 1 PM Gen4",
				"desc": "Shelly Mini 1 PM Gen4 with Zigbee",
				"beta": {
					"version": "1.6.0-beta1",
					"build_id": "20250410-085746/1.6.0-beta1-g2554734"
				}
			}
		},
		"reset_reason": 3,
		"utc_offset": 7200
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"rssi": -54
	},
	"ws": {
		"connected": false
	}
}
```

### Shelly Dimmer G4

#### /shelly

```
{
	"name": "Shelly Dimmer G4",
	"id": "shellydimmerg4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4DM-0A101WWL",
	"gen": 4,
	"fw_id": "20250612-114743/gac8e021",
	"ver": "1.8.99-dimmerg4samples0",
	"app": "DimmerG4",
	"auth_en": false,
	"auth_domain": null,
	"matter": false
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": false
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "button",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"input:1": {
		"id": 1,
		"name": null,
		"type": "button",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"light:0": {
		"id": 0,
		"name": null,
		"initial_state": "restore_last",
		"auto_on": false,
		"auto_on_delay": 60.0,
		"auto_off": false,
		"auto_off_delay": 60.0,
		"transition_duration": 3.0,
		"min_brightness_on_toggle": 3,
		"night_mode": {
			"enable": false,
			"brightness": 50,
			"active_between": []
		},
		"range_map": [
			0,
			100
		],
		"button_fade_rate": 3,
		"button_presets": {
			"button_doublepush": {
				"brightness": 100
			}
		},
		"in_mode": "dim",
		"current_limit": 1.2,
		"power_limit": 240,
		"undervoltage_limit": 100,
		"voltage_limit": 280
	},
	"matter": {
		"enable": false
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shellydimmerg4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shellydimmerg4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"sys": {
		"device": {
			"name": "Shelly Dimmer G4",
			"mac": "000000000000",
			"fw_id": "20250612-114743/gac8e021",
			"discoverable": true,
			"eco_mode": false
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"file_log": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 15
	},
	"wifi": {
		"ap": {
			"ssid": "ShellyDimmerG4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": null
	},
	"input:1": {
		"id": 1,
		"state": null
	},
	"knx": {},
	"light:0": {
		"id": 0,
		"source": "dim",
		"output": false,
		"brightness": 100,
		"temperature": {
			"tC": 50.2,
			"tF": 122.3
		},
		"aenergy": {
			"total": 3140.037,
			"by_minute": [
				0.0,
				0.0,
				0.0
			],
			"minute_ts": 1767849360
		},
		"apower": 0.0,
		"current": 0.0,
		"voltage": 237.0
	},
	"matter": {
		"num_fabrics": 0,
		"commissionable": false
	},
	"mqtt": {
		"connected": false
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "06:16",
		"unixtime": 1767849378,
		"last_sync_ts": 1767848742,
		"uptime": 14488373,
		"ram_size": 345624,
		"ram_free": 206608,
		"ram_min_free": 154188,
		"fs_size": 917504,
		"fs_free": 397312,
		"cfg_rev": 15,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {},
		"reset_reason": 1,
		"utc_offset": 3600
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"bssid": "00:00:00:00:00:00",
		"rssi": -49,
		"sta_ip6": [
			"::1"
		]
	},
	"ws": {
		"connected": false
	}
}
```

### Shelly i4 G4

#### /shelly

```
{
	"name": "Test - Shelly i4 G4",
	"id": "shellyi4g4-XXXXXXXXXXXX",
	"mac": "000000000000",
	"slot": 0,
	"model": "S4SN-0A24X",
	"gen": 4,
	"fw_id": "20251020-070250/gbabfccd",
	"ver": "1.8.99-i4g4samples0",
	"app": "I4G4",
	"auth_en": false,
	"auth_domain": null,
	"matter": true
}
```

#### /rpc/Shelly.GetConfig

```
{
	"ble": {
		"enable": false,
		"rpc": {
			"enable": true
		}
	},
	"bthome": {},
	"cloud": {
		"enable": true,
		"server": "shelly-13-eu.shelly.cloud:6022/jrpc"
	},
	"input:0": {
		"id": 0,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"input:1": {
		"id": 1,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"input:2": {
		"id": 2,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"input:3": {
		"id": 3,
		"name": null,
		"type": "switch",
		"enable": true,
		"invert": false,
		"factory_reset": true
	},
	"knx": {
		"enable": false,
		"ia": "15.15.255",
		"routing": {
			"addr": "224.0.23.12:3671"
		}
	},
	"matter": {
		"enable": true
	},
	"modbus": {
		"enable": true
	},
	"mqtt": {
		"enable": false,
		"server": null,
		"client_id": "shellyi4g4-XXXXXXXXXXXX",
		"user": null,
		"ssl_ca": null,
		"topic_prefix": "shellyi4g4-XXXXXXXXXXXX",
		"rpc_ntf": true,
		"status_ntf": false,
		"use_client_cert": false,
		"enable_rpc": true,
		"enable_control": true
	},
	"sys": {
		"device": {
			"name": "Test - Shelly i4 G4",
			"mac": "000000000000",
			"fw_id": "20251020-070250/gbabfccd",
			"discoverable": true,
			"eco_mode": false,
			"addon_type": null,
			"tls_check_cert_validity_time": true,
			"enhanced_security": false
		},
		"location": {
			"tz": "Europe/Berlin",
			"lat": 0.000000,
			"lon": 0.000000
		},
		"debug": {
			"level": 2,
			"file_level": null,
			"mqtt": {
				"enable": false
			},
			"websocket": {
				"enable": false
			},
			"file_log": {
				"enable": false
			},
			"udp": {
				"addr": null
			}
		},
		"ui_data": {},
		"rpc_udp": {
			"dst_addr": null,
			"listen_port": null
		},
		"sntp": {
			"server": "time.cloudflare.com"
		},
		"cfg_rev": 10
	},
	"wifi": {
		"ap": {
			"ssid": "ShellyI4G4-XXXXXXXXXXXX",
			"is_open": true,
			"enable": false,
			"range_extender": {
				"enable": false
			}
		},
		"sta": {
			"ssid": "SSID",
			"is_open": false,
			"enable": true,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"sta1": {
			"ssid": null,
			"is_open": true,
			"enable": false,
			"ipv4mode": "dhcp",
			"ip": null,
			"netmask": null,
			"gw": null,
			"nameserver": null
		},
		"roam": {
			"rssi_thr": -80,
			"interval": 60
		}
	},
	"ws": {
		"enable": false,
		"server": null,
		"ssl_ca": "ca.pem"
	}
}
```

#### /rpc/Shelly.GetStatus

```
{
	"ble": {},
	"bthome": {
		"errors": [
			"bluetooth_disabled"
		]
	},
	"cloud": {
		"connected": true
	},
	"input:0": {
		"id": 0,
		"state": false
	},
	"input:1": {
		"id": 1,
		"state": false
	},
	"input:2": {
		"id": 2,
		"state": false
	},
	"input:3": {
		"id": 3,
		"state": false
	},
	"knx": {},
	"matter": {
		"num_fabrics": 0,
		"commissionable": true
	},
	"modbus": {},
	"mqtt": {
		"connected": false
	},
	"sys": {
		"mac": "000000000000",
		"restart_required": false,
		"time": "14:17",
		"unixtime": 1767964656,
		"last_sync_ts": 1767964338,
		"uptime": 325,
		"ram_size": 344160,
		"ram_free": 178808,
		"ram_min_free": 161052,
		"fs_size": 917504,
		"fs_free": 462848,
		"cfg_rev": 10,
		"kvs_rev": 0,
		"schedule_rev": 0,
		"webhook_rev": 0,
		"btrelay_rev": 0,
		"available_updates": {},
		"reset_reason": 3,
		"backup": {},
		"utc_offset": 3600
	},
	"wifi": {
		"sta_ip": "192.168.33.1",
		"status": "got ip",
		"ssid": "SSID",
		"bssid": "00:00:00:00:00:00",
		"rssi": -45,
		"sta_ip6": [
			"::1"
		]
	},
	"ws": {
		"connected": false
	}
}
```

## Shelly Presence

### /shelly

{"name":"testbed-presence","id":"shellypresence-XXXXXXXXXXXX","mac":"000000000000","slot":1,"model":"S4SN-0U61X","gen":4,"fw_id":"20 
  260429-095812/g00978d4","ver":"2.0.0-beta1presence0","app":"PresenceG4","auth_en":false,"auth_domain":null,"matter":false,"provision":"complete","enha 
  nced_security":false}

### Shelly.GetConfig

{"ble":{"rpc":{"enable":false}},"bthome":{},"cloud":{"enable":false,"server":"iot.shelly.cloud:6012/jrpc"},"illuminance:0":{"id":0, "name":null,       
  "dark_thr":10, "bright_thr":50},"matter":{"enable":false,"presence":{"zones":1}},"mqtt":{"enable":false,"server":null,"client_id":"shellypresence-ccba 
  97eca994","user":null,"ssl_ca":null,"topic_prefix":"shellypresence-XXXXXXXXXXXX","rpc_ntf":true,"status_ntf":false,"use_client_cert":false,"enable_rpc 
  ":true,"enable_control":true},"presence":{"enable":true,"zmin":0.00,"zmax":3.00,"sensor":{"flipped":false,"height":2.00,"tilt":15.00,"points":40,"velo 
  city":0.01,"snr":50,"max_velocity":20.00,"position":"center","power":"high","sensitivity":"medium","state":{"det_act_thr":3,"det_free_thr":3,"act_free 
  _thr":12,"stat_free_thr":50,"sleep_free_thr":100}},"ui":{"imperial":false},"blind":[],"leds":{"brightness":20.00,"night_mode":{"enable":false,"brightn 
  ess":20.00,"active_between":[]}},"main_zone":"presencezone:200"},"sys":{"device":{"name":"testbed-presence","mac":"1234XXXXXXXX","fw_id":"20260429-095 
  812/g00978d4","discoverable":true,"eco_mode":false,"tls_check_cert_validity_time":true,"enhanced_security":false},"location":{"tz":"Europe/Berlin","la 
  t":50.541200,"lon":0.000000},"debug":{"level":2,"file_level":null,"mqtt":{"enable":false},"websocket":{"enable":false},"file_log":{"enable":false},"ud 
  p":{"addr":null}},"ui_data":{"device_revision":"0-14"},"rpc_udp":{"dst_addr":null,"listen_port":null},"sntp":{"server":"time.cloudflare.com"},"cfg_rev 
  ":15},"wifi":{"ap":{"ssid":"ShellyPresence-XXXXXXXXXXXX","is_open":true, "enable":false, "range_extender":                                             
  {"enable":false}},"sta":{"ssid":"MyWiFi","is_open":false, "enable":true,                                                                      
  "ipv4mode":"dhcp","ip":null,"netmask":null,"gw":null,"nameserver":null},"sta1":{"ssid":null,"is_open":true, "enable":false, "ipv4mode":"dhcp","ip":nul 
  l,"netmask":null,"gw":null,"nameserver":null},"roam":{"rssi_thr":-80,"interval":60}},"ws":{"enable":false,"server":null,"ssl_ca":"ca.pem"}};           
  GetStatus: {"ble":{},"bthome":{},"cloud":{"connected":false},"illuminance:0":{"id": 0,                                                                 
  "illumination":"dark"},"matter":{"num_fabrics":0,"commissionable":false},"mqtt":{"connected":false},"presence":{"sensor_ver":null},"sys":{"mac":"CCBA9 
  7ECA994","restart_required":false,"time":"23:46","unixtime":1788472016,"last_sync_ts":1788471838,"uptime":182,"ram_size":343824,"ram_free":198908,"ram 
  _min_free":169852,"fs_size":917504,"fs_free":471040,"cfg_rev":15,"kvs_rev":0,"schedule_rev":0,"webhook_rev":0,"btrelay_rev":0,"available_updates":{"be 
  ta":{"version":"2.0.1-beta1"},"stable":{"version":"2.0.0"}},"alt":{"PresenceG4ZB":{"name":"Shelly Presence Gen4","desc":"Presence Gen4 with            
  Zigbee","beta":{"version":"2.0.1-beta1","build_id":"20260819-101713/2.0.1-beta1-g8a88c73"},"stable":{"version":"2.0.0","build_id":"20260710-101157/2.0 
  .0-g87fbfa4"}}},"reset_reason":1,"utc_offset":7200},"wifi":{"sta_ip":"192.168.1.187","status":"got                                                     
  ip","ssid":"MyWiFi","channel":6,"rssi":-53,"bssid":"e0:63:da:77:b3:ff","sta_ip6":["fe80::ceba:97ff:feec:a994"]},"ws":{"connected":false}};    

### Presence.GetConfig:

{"enable":true,"zmin":0.00,"zmax":3.00,"sensor":{"flipped":false,"height":2.00,"tilt":15.00,"points":40,"velocity":0.01,"snr":50," 
  max_velocity":20.00,"position":"center","power":"high","sensitivity":"medium","state":{"det_act_thr":3,"det_free_thr":3,"act_free_thr":12,"stat_free_t 
  hr":50,"sleep_free_thr":100}},"ui":{"imperial":false},"blind":[],"leds":{"brightness":20.00,"night_mode":{"enable":false,"brightness":20.00,"active_be 
  tween":[]}},"main_zone":"presencezone:200"}
  