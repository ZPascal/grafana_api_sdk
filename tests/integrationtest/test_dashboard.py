import os

import json
from unittest import TestCase

import httpx

from grafana_api.model import APIModel
from grafana_api.dashboard import Dashboard
from grafana_api.folder import Folder


class DashboardTest(TestCase):
    model: APIModel = APIModel(
        host=os.environ["GRAFANA_HOST"],
        token=os.environ["GRAFANA_TOKEN"],
        http2_support=True if os.environ["HTTP2"] == "True" else False,
    )
    dashboard: Dashboard = Dashboard(model)
    folder: Folder = Folder(model)

    def test_a_dashboard_creation(self):
        with open(
            f"{os.getcwd()}{os.sep}tests{os.sep}integrationtest{os.sep}resources{os.sep}dashboard.json"
        ) as file:
            json_dashboard = json.load(file)

        self.dashboard.create_or_update_dashboard(
            message="Create a new test dashboard",
            dashboard_json=json_dashboard.get("dashboard"),
            dashboard_path=os.environ["GRAFANA_DASHBOARD_PATH"],
            overwrite=True,
        )

        self.assertEqual(
            "test1",
            self.dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_path=os.environ["GRAFANA_DASHBOARD_PATH"],
                dashboard_name=os.environ["GRAFANA_DASHBOARD_NAME"],
            )["uid"],
        )
        self.assertEqual(
            72,
            self.folder.get_folder_id_by_dashboard_path(
                dashboard_path=os.environ["GRAFANA_DASHBOARD_PATH"]
            ),
        )

    def test_b_get_dashboard(self):
        with open(
            f"{os.getcwd()}{os.sep}tests{os.sep}integrationtest{os.sep}resources{os.sep}dashboard_expected_result.json"
        ) as file:
            json_dashboard = json.load(file)

        self.assertEqual(
            self.dashboard.get_dashboard_by_uid("tests").get("dashboard"),
            json_dashboard.get("dashboard"),
        )

    def test_c_dashboard_deletion(self):
        self.dashboard.delete_dashboard_by_name_and_path(
            dashboard_path=os.environ["GRAFANA_DASHBOARD_PATH"],
            dashboard_name=os.environ["GRAFANA_DASHBOARD_NAME"],
        )

    def test_d_dashboard_creation_general_folder(self):
        with open(
            f"{os.getcwd()}{os.sep}tests{os.sep}integrationtest{os.sep}resources{os.sep}dashboard.json"
        ) as file:
            json_dashboard = json.load(file)

        self.dashboard.create_or_update_dashboard(
            message="Create a new test dashboard",
            dashboard_json=json_dashboard.get("dashboard"),
            dashboard_path="General",
            overwrite=True,
        )

        self.assertEqual(
            "test1",
            self.dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_path="General",
                dashboard_name=os.environ["GRAFANA_DASHBOARD_NAME"],
            )["uid"],
        )
        self.assertEqual(
            0, self.folder.get_folder_id_by_dashboard_path(dashboard_path="General")
        )

    def test_e_dashboard_deletion_general_folder(self):
        self.dashboard.delete_dashboard_by_name_and_path(
            dashboard_path="General",
            dashboard_name=os.environ["GRAFANA_DASHBOARD_NAME"],
        )

    def test_wrong_token(self):
        model: APIModel = APIModel(
            host=os.environ["GRAFANA_HOST"],
            token="test",
        )

        dashboard: Dashboard = Dashboard(model)

        with self.assertRaises(httpx.ConnectError):
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_path=os.environ["GRAFANA_DASHBOARD_PATH"],
                dashboard_name=os.environ["GRAFANA_DASHBOARD_NAME"],
            )

    def test_h_public_dashboards(self):
        public_dashboards: dict = {"page": 1, "perPage": 1000, "publicDashboards": [], "totalCount": 0}
        self.assertEqual(public_dashboards, self.dashboard.get_public_dashboards())

        public_dashboard_uid: str = self.dashboard.create_public_dashboard("tests").get(
            "uid"
        )

        self.assertIsNotNone(public_dashboard_uid)
        self.assertEqual(
            public_dashboard_uid,
            self.dashboard.get_public_dashboard_by_uid("tests").get("uid"),
        )

        self.assertEqual(
            True,
            self.dashboard.update_public_dashboard(
                "tests", public_dashboard_uid, time_selection_enabled=True
            ).get("timeSelectionEnabled"),
        )
        self.dashboard.delete_public_dashboard("tests", public_dashboard_uid)

        self.assertEqual(public_dashboards, self.dashboard.get_public_dashboards())

    def test_i_get_panel_data(self):
        dashboard_json: dict = {
            "uid": "panel-data-test",
            "title": "Panel data test",
            "time": {"from": "now-5m", "to": "now"},
            "panels": [
                {
                    "id": 1,
                    "type": "timeseries",
                    "datasource": {"type": "testdata", "uid": "5yBH2Yxnk"},
                    "targets": [{"refId": "A", "scenarioId": "random_walk"}],
                }
            ],
        }
        self.dashboard.create_or_update_dashboard(
            message="Create the panel data test dashboard",
            dashboard_json=dashboard_json,
            dashboard_path="General",
            overwrite=True,
        )

        try:
            results: dict = self.dashboard.get_panel_data("panel-data-test", 1)

            self.assertIn("A", results)
            self.assertNotEqual([], results["A"].get("frames"))
        finally:
            self.dashboard.delete_dashboard_by_name_and_path(
                dashboard_path="General", dashboard_name="Panel data test"
            )
