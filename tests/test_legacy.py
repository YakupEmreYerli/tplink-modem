"""Legacy (C5v-style) client: host list in access-point mode."""
from tplink_modem.legacy import LegacyCgiClient

TABLES = {
    "LAN_WLAN": [{"_stack": "1,1,0,0,0,0", "SSID": "Home", "X_TP_Band": "2.4GHz", "enable": "1"},
                 {"_stack": "1,5,0,0,0,0", "SSID": "Home", "X_TP_Band": "5GHz", "enable": "1"}],
    "LAN_WLAN_ASSOC_DEV": [{"_stack": "1,5,1,0,0,0", "associatedDeviceMACAddress": "aa:bb:cc:dd:ee:01",
                            "X_TT_SignalStrength": "-59", "lastDataTransmitRate": "780"},
                           {"_stack": "1,1,1,0,0,0", "associatedDeviceMACAddress": "AA:BB:CC:DD:EE:02",
                            "X_TT_SignalStrength": "-49", "lastDataTransmitRate": "54"}],
}


def client(hosts):
    c = LegacyCgiClient.__new__(LegacyCgiClient)
    c._gl = lambda oid, gs=False: hosts if oid == "LAN_HOST_ENTRY" else TABLES.get(oid, [])
    return c


def test_access_point_lists_wifi_clients_without_host_table():
    out = {d["mac"]: d for d in client([]).hosts()}
    assert set(out) == {"AA:BB:CC:DD:EE:01", "AA:BB:CC:DD:EE:02"}
    assert out["AA:BB:CC:DD:EE:01"]["connection"] == "wifi 5GHz"
    assert out["AA:BB:CC:DD:EE:01"]["ssid"] == "Home"
    assert out["AA:BB:CC:DD:EE:01"]["signal_dbm"] == -59
    assert out["AA:BB:CC:DD:EE:02"]["active"] and out["AA:BB:CC:DD:EE:02"]["ip"] == ""


def test_host_table_entry_is_not_duplicated():
    hosts = [{"MACAddress": "AA:BB:CC:DD:EE:01", "IPAddress": "10.0.0.5", "hostName": "pc", "active": "1",
              "layer2Interface": "InternetGatewayDevice.LANDevice.1.WLANConfiguration.5"}]
    out = client(hosts).hosts()
    assert len(out) == 2
    assert [d for d in out if d["mac"] == "AA:BB:CC:DD:EE:01"][0]["ip"] == "10.0.0.5"
