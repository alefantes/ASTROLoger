"""Contract checks for polling a N.I.N.A. Connector HTTP snapshot."""

import copy
import importlib.util
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
SPEC = importlib.util.spec_from_file_location(
    "nina_connector_plugin_test", ROOT / "plugins" / "nina" / "backend" / "plugin.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
from app.models.plugin import Plugin as PluginModel  # noqa: E402


def snapshot():
    def target(name, count):
        return {
            "sequence_type": "simple", "is_running": False,
            "session_name": name, "object_name": name,
            "ra_hours": 19.102774292, "dec_degrees": -6.89590536,
            "ra": "19 06 10.0", "dec": "-06 53 45.3",
            "latitude_degrees": 60, "longitude_degrees": 30.299722,
            "elevation_m": 0, "ambient_temperature_c": None,
            "humidity_percent": None, "optical_train": None,
            "exposures": [{
                "planned_count": count, "captured_count": 0,
                "exposure_seconds": 1, "filter": None, "gain": None,
                "camera_temperature_setpoint_c": 0, "image_type": "LIGHT",
            }],
            "planned_frames": count, "captured_frames": 0,
            "started_at_utc": None, "ended_at_utc": None,
        }

    return {
        "has_session": True,
        "simple": {"is_present": True, "is_running": False, "target_count": 2},
        "advanced": {"is_present": False, "is_running": False, "target_count": 0},
        "sessions": [target("LDN 531", 1), target("LDN 533", 2)],
    }


class FakeConnector(BaseHTTPRequestHandler):
    payload = snapshot()
    status = 200

    def do_GET(self):
        if self.path != "/api/v1/session/current":
            self.send_error(404)
            return
        body = json.dumps(self.payload).encode("utf-8")
        self.send_response(self.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        pass


class NinaConnectorPluginTests(unittest.TestCase):
    def setUp(self):
        FakeConnector.payload = snapshot()
        FakeConnector.status = 200
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), FakeConnector)
        self.server_thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.server_thread.start()
        self.address = f"http://127.0.0.1:{self.server.server_address[1]}/api/v1/session/current"

        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        PluginModel.__table__.create(self.engine)
        sessions = sessionmaker(bind=self.engine)

        def test_db():
            with sessions() as db:
                yield db

        self.plugin = MODULE.Plugin("nina", {"version": "0.3.0"})
        app = FastAPI()
        app.dependency_overrides[MODULE.get_db] = test_db
        app.include_router(self.plugin.get_routes(), prefix="/api/v1")
        self.client = TestClient(app)
        self.endpoint = "/api/v1/plugins/nina"

    def tearDown(self):
        self.client.close()
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join(timeout=3)
        self.engine.dispose()

    def save_address(self, address=None):
        return self.client.put(f"{self.endpoint}/config", json={"address": address or self.address})

    def test_saved_address_polls_two_targets_and_maps_formatted_coordinates(self):
        self.assertEqual(self.client.get(f"{self.endpoint}/config").json()["address"], MODULE.DEFAULT_ADDRESS)
        response = self.save_address(self.address.replace("/api/v1/session/current", ""))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["address"], self.address)
        self.assertEqual(self.client.get(f"{self.endpoint}/config").json()["address"], self.address)

        response = self.client.get(f"{self.endpoint}/session/current")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual([row["session"]["title"] for row in data["sessions"]], ["LDN 531", "LDN 533"])
        first = data["sessions"][0]["session"]
        self.assertEqual((first["ra"], first["dec"]), ("19 06 10.0", "-06 53 45.3"))
        self.assertEqual((first["latitude"], first["longitude"]), (60, 30.299722))
        self.assertEqual((first["frame_count"], first["exposures"][0]["exposure"]), (1, 1))
        self.assertIsNone(first["exposures"][0]["gain"])
        self.assertEqual(data["sessions"][1]["session"]["frame_count"], 2)

    def test_empty_snapshot_and_upstream_not_ready(self):
        self.save_address()
        FakeConnector.payload = {
            "has_session": False,
            "simple": {"is_present": False, "is_running": False, "target_count": 0},
            "advanced": {"is_present": False, "is_running": False, "target_count": 0},
            "sessions": [],
        }
        data = self.client.get(f"{self.endpoint}/session/current").json()
        self.assertFalse(data["has_session"])
        self.assertEqual(data["sessions"], [])

        FakeConnector.status = 503
        response = self.client.get(f"{self.endpoint}/session/current")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["detail"], "nina_connector_not_ready")

    def test_non_light_exposures_are_not_mislabelled_as_light(self):
        self.save_address()
        payload = copy.deepcopy(snapshot())
        bias = copy.deepcopy(payload["sessions"][0]["exposures"][0])
        bias.update(planned_count=20, exposure_seconds=0, image_type="BIAS")
        payload["sessions"][0]["exposures"].append(bias)
        payload["sessions"][0]["planned_frames"] = 21
        payload["sessions"][0].pop("ra")
        payload["sessions"][0].pop("dec")
        FakeConnector.payload = payload

        entry = self.client.get(f"{self.endpoint}/session/current").json()["sessions"][0]
        self.assertTrue(entry["has_unmapped_exposures"])
        self.assertEqual(entry["planned_frames"], 21)
        self.assertEqual(entry["session"]["frame_count"], 1)
        self.assertEqual(len(entry["session"]["exposures"]), 1)
        self.assertEqual(entry["session"]["ra"], "19 06 10.0")
        self.assertEqual(entry["session"]["dec"], "-06 53 45.3")

    def test_invalid_address_is_not_saved(self):
        for address in ("https://127.0.0.1:1889", "http://example.com:1889",
                        "http://127.0.0.1:1889/wrong", "http://127.0.0.1:0"):
            response = self.save_address(address)
            self.assertEqual(response.status_code, 422)
        self.assertEqual(self.client.get(f"{self.endpoint}/config").json()["address"], MODULE.DEFAULT_ADDRESS)


if __name__ == "__main__":
    unittest.main()
