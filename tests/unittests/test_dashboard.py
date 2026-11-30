import json
from unittest import TestCase
from unittest.mock import MagicMock, patch

from grafana_api.model import APIModel
from grafana_api.dashboard import Dashboard


class DashboardTestCase(TestCase):
    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_create_or_update_dashboard(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = {"status": "success"}

        self.assertEqual(
            None,
            dashboard.create_or_update_dashboard(
                dashboard_path="test",
                dashboard_json={"test": "test"},
                message="test",
            ),
        )

    def test_create_or_update_dashboard_no_dashboard_path_defined(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.create_or_update_dashboard(
                dashboard_path="", dashboard_json={"test": "test"}, message="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_create_or_update_dashboard_update_not_possible(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = {"status": "error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.create_or_update_dashboard(
                dashboard_path="test",
                dashboard_json={"test": "test"},
                message="test",
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_create_or_update_dashboard_general_folder_omits_folder_uid(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = None
        call_the_api_mock.return_value = {"status": "success"}

        dashboard.create_or_update_dashboard(
            dashboard_path="General",
            dashboard_json={"test": "test"},
            message="test",
        )

        payload = json.loads(call_the_api_mock.call_args[0][2])
        self.assertNotIn("folderUid", payload)

    @patch("grafana_api.api.Api.call_the_api")
    @patch(
        "grafana_api.dashboard.Dashboard.get_dashboard_uid_and_id_by_name_and_folder"
    )
    def test_delete_dashboard_by_name_and_path(
        self, dashboard_uid_and_id_by_name_and_folder_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        dashboard_uid_and_id_by_name_and_folder_mock.return_value = {"uid": "test", "id": 10}

        call_the_api_mock.return_value = {"message": "Dashboard test deleted"}

        self.assertEqual(
            None,
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_name="test", dashboard_path="test"
            ),
        )

    def test_delete_dashboard_by_name_and_path_no_dashboard_name(
        self,
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_name="", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch(
        "grafana_api.dashboard.Dashboard.get_dashboard_uid_and_id_by_name_and_folder"
    )
    def test_delete_dashboard_by_name_and_path_deletion_list_empty(
        self, dashboard_uid_and_id_by_name_and_folder_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        dashboard_uid_and_id_by_name_and_folder_mock.return_value = {}
        call_the_api_mock.return_value = {"message": "error"}
        with self.assertRaises(ValueError):
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_name="test", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch(
        "grafana_api.dashboard.Dashboard.get_dashboard_uid_and_id_by_name_and_folder"
    )
    def test_delete_dashboard_by_name_and_path_dashboard_uid_id_is_none(
        self, dashboard_uid_and_id_by_name_and_folder_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        dashboard_uid_and_id_by_name_and_folder_mock.return_value = None
        call_the_api_mock.return_value = {"message": "error"}
        with self.assertRaises(ValueError):
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_name="test", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch(
        "grafana_api.dashboard.Dashboard.get_dashboard_uid_and_id_by_name_and_folder"
    )
    def test_delete_dashboard_by_name_and_path_deletion_not_possible(
        self, dashboard_uid_and_id_by_name_and_folder_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        dashboard_uid_and_id_by_name_and_folder_mock.return_value = {"uid": "test", "id": 10}

        call_the_api_mock.return_value = {"message": "error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.delete_dashboard_by_name_and_path(
                dashboard_name="test", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = [{"uid": "test", "title": "test", "id": 10}]

        self.assertEqual(
            {"uid": "test", "id": 10},
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="test"
            ),
        )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_no_id_inside_dashboard_meta_object(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = [{"uid": "test", "title": "test"}]

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_no_title_inside_dashboard_meta_object(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = [{"uid": "test", "id": 1}]

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_no_matched_title_inside_dashboard_meta_object(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = [{"uid": "test", "title": "test123", "id": 1}]

        self.assertEqual(
            None,
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="test"
            ),
        )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_empty_result(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "test-uid"
        call_the_api_mock.return_value = []

        self.assertEqual(
            None,
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="test"
            ),
        )

    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_general_folder_query(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = None
        call_the_api_mock.return_value = []

        self.assertEqual(
            None,
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="test", dashboard_path="General"
            ),
        )
        self.assertEqual(
            "/api/search?query=test&type=dash-db",
            call_the_api_mock.call_args[0][0],
        )

    def test_get_dashboard_uid_and_id_by_name_and_folder_no_dashboard_name_defined(
        self,
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name="", dashboard_path="test"
            )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"dashboard": "test"}

        self.assertEqual(
            {"dashboard": "test"}, dashboard.get_dashboard_by_uid(uid="test")
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_by_uid_no_dashboard(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_by_uid(uid="test")

    def test_get_dashboard_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_by_uid(uid="")

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_home(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"dashboard": "test"}

        self.assertEqual({"dashboard": "test"}, dashboard.get_dashboard_home())

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_home_no_dashboard(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_home()

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_tags(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = [{"term": "test", "count": 4}]

        self.assertEqual(
            [{"term": "test", "count": 4}], dashboard.get_dashboard_tags()
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_tags_no_tags(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = []

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_tags()

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_permissions(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = [{"role": "test", "count": 4}]

        self.assertEqual(
            [{"role": "test", "count": 4}],
            dashboard.get_dashboard_permissions(1),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_permissions_empty_list(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = []

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_permissions(1)

    def test_get_dashboard_permissions_no_id(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_permissions(0)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_permissions_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = [{"role": "test", "count": 4}]

        self.assertEqual(
            [{"role": "test", "count": 4}],
            dashboard.get_dashboard_permissions_by_uid("test"),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_permissions_by_uid_empty_list(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = []

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_permissions_by_uid("test")

    def test_get_dashboard_permissions_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_permissions_by_uid("")

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_dashboard_permissions(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"message": "Dashboard permissions updated"}

        self.assertEqual(
            None, dashboard.update_dashboard_permissions(1, {"test": "test"})
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_dashboard_permissions_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"message": "Error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.update_dashboard_permissions(1, {"test": "test"})

    def test_update_dashboard_permissions_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.update_dashboard_permissions(0, MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_dashboard_permissions_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"message": "Dashboard permissions updated"}

        self.assertEqual(
            None,
            dashboard.update_dashboard_permissions_by_uid("test", {"test": "test"}),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_dashboard_permissions_by_uid_error_response(
        self, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"message": "Error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.update_dashboard_permissions_by_uid("test", {"test": "test"})

    def test_update_dashboard_permissions_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.update_dashboard_permissions_by_uid("", MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_versions(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = [{"id": "test"}]

        self.assertEqual([{"id": "test"}], dashboard.get_dashboard_versions(1))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_versions_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = []

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_versions(1)

    def test_get_dashboard_versions_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_versions(0)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_versions_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = [{"uid": "test"}]

        self.assertEqual(
            [{"uid": "test"}], dashboard.get_dashboard_versions_by_uid("test")
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_versions_by_uid_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = []

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_versions_by_uid("test")

    def test_get_dashboard_versions_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_versions_by_uid("")

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_version(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"id": "test"}

        self.assertEqual({"id": "test"}, dashboard.get_dashboard_version(1, 10))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_version_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_version(1, MagicMock())

    def test_get_dashboard_version_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_version(0, MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_gget_dashboard_version_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"uid": "test"}

        self.assertEqual(
            {"uid": "test"}, dashboard.get_dashboard_version_by_uid("test", 10)
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_dashboard_version_by_uid_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_dashboard_version_by_uid("test", MagicMock())

    def test_get_dashboard_version_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_dashboard_version_by_uid("", MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_restore_dashboard_version(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": "success"}

        self.assertEqual(
            None, dashboard.restore_dashboard_version(1, {"version": 1})
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_restore_dashboard_version_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": "error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.restore_dashboard_version(1, {"version": 1})

    def test_restore_dashboard_version_no_id(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.restore_dashboard_version(0, MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_restore_dashboard_version_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": "success"}

        self.assertEqual(
            None,
            dashboard.restore_dashboard_version_by_uid("test", {"version": 1}),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_restore_dashboard_version_by_uid_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": "error"}

        with self.assertRaises(Exception):  # noqa: B017
            dashboard.restore_dashboard_version_by_uid("test", {"version": 1})

    def test_restore_dashboard_version_by_uid_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.restore_dashboard_version_by_uid("", MagicMock())

    @patch("grafana_api.api.Api.call_the_api")
    def test_calculate_dashboard_diff(self, call_the_api_non_json_output_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_non_json_output_mock.return_value.status_code = 200
        call_the_api_non_json_output_mock.return_value.text = "test"
        self.assertEqual(
            "test",
            dashboard.calculate_dashboard_diff(
                {"dashboardId": 1, "version": 1},
                {"dashboardId": 2, "version": 1},
            ),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_calculate_dashboard_diff_error_response(
        self, call_the_api_non_json_output_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_non_json_output_mock.status_code.return_value = 400
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.calculate_dashboard_diff(
                {"dashboardId": 1, "version": 1},
                {"dashboardId": 2, "version": 1},
            )

    def test_calculate_dashboard_diff_no_dashboard_id_and_version_base(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.calculate_dashboard_diff({}, MagicMock())

    def test_calculate_dashboard_diff_no_valid_diff_type(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.calculate_dashboard_diff({}, MagicMock(), "test")

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboards(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        self.assertEqual(
            {"test": "test"},
            dashboard.get_public_dashboards(),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboards_defined_perpage(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        self.assertEqual(
            {"test": "test"},
            dashboard.get_public_dashboards(per_page=1000),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboards_defined_page(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        self.assertEqual(
            {"test": "test"},
            dashboard.get_public_dashboards(page=1),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboards_defined_perpage_and_page(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        self.assertEqual(
            {"test": "test"},
            dashboard.get_public_dashboards(per_page=1000, page=1),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboards_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_public_dashboards()

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboard_by_uid(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        self.assertEqual(
            {"test": "test"},
            dashboard.get_public_dashboard_by_uid("test"),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboard_by_uid_missing_value(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        with self.assertRaises(ValueError):
            dashboard.get_public_dashboard_by_uid("")

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_public_dashboard_by_uid_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {}
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.get_public_dashboard_by_uid("test")

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        self.assertEqual(
            {"status": 200, "test": "test"},
            dashboard.create_public_dashboard("test"),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard_missing_value(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        with self.assertRaises(ValueError):
            dashboard.create_public_dashboard("")

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 400}
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.create_public_dashboard("test")

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard_error(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 500}
        self.assertEqual(None, dashboard.create_public_dashboard("test"))

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard_with_none_default(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        self.assertEqual(
            {"status": 200, "test": "test"},
            dashboard.create_public_dashboard("test", None),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_create_public_dashboard_with_explicit_object(self, call_the_api_mock):
        from grafana_api.model import PublicDashboard

        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)
        public_dashboard = PublicDashboard(
            uid="test-uid",
            access_token="test-token",
            time_selection_enabled=True,
            is_enabled=True,
            annotations_enabled=True,
            share="public",
        )

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        self.assertEqual(
            {"status": 200, "test": "test"},
            dashboard.create_public_dashboard("test", public_dashboard),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_public_dashboard(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        self.assertEqual(
            {"status": 200, "test": "test"},
            dashboard.update_public_dashboard(
                "test", "test", True, True, True, "public"
            ),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_public_dashboard_missing_value(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        with self.assertRaises(ValueError):
            dashboard.update_public_dashboard("", "")

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_public_dashboard_missing_value_public_dashboard(
        self, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        with self.assertRaises(ValueError):
            dashboard.update_public_dashboard("test", "test")

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_public_dashboard_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 400}
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.update_public_dashboard("test", "test", True)

    @patch("grafana_api.api.Api.call_the_api")
    def test_update_public_dashboard_error(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 500}
        self.assertEqual(None, dashboard.update_public_dashboard("test", "test", True))

    @patch("grafana_api.api.Api.call_the_api")
    def test_delete_public_dashboard(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 200, "test": "test"}
        self.assertEqual(
            None,
            dashboard.delete_public_dashboard("test", "test"),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_delete_public_dashboard_missing_value(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"test": "test"}
        with self.assertRaises(ValueError):
            dashboard.delete_public_dashboard("", "")

    @patch("grafana_api.api.Api.call_the_api")
    def test_delete_public_dashboard_error_response(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 401}
        with self.assertRaises(Exception):  # noqa: B017
            dashboard.delete_public_dashboard("test", "test")

    @patch("grafana_api.api.Api.call_the_api")
    def test_delete_public_dashboard_error(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = {"status": 500}
        self.assertEqual(None, dashboard.delete_public_dashboard("test", "test"))


class DashboardPanelDataTestCase(TestCase):
    @staticmethod
    def _dashboard(panels: list) -> dict:
        return {
            "dashboard": {
                "uid": "dash",
                "time": {"from": "now-24h", "to": "now"},
                "panels": panels,
            }
        }

    DATASOURCES: list = [
        {"id": 1, "uid": "prom", "name": "Prometheus", "type": "prometheus", "isDefault": False},
        {"id": 2, "uid": "loki", "name": "Loki", "type": "loki", "isDefault": True},
    ]

    @staticmethod
    def _sent_payload(call_the_api_mock) -> dict:
        return json.loads(call_the_api_mock.call_args_list[-1].args[2])

    def _sent_queries(self, call_the_api_mock) -> list:
        return self._sent_payload(call_the_api_mock)["queries"]

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"type": "prometheus", "uid": "prom"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {"frames": []}}},
        ]

        self.assertEqual(
            {"A": {"frames": []}}, dashboard.get_panel_data("dash", 2)
        )
        self.assertEqual(
            {
                "from": "now-24h",
                "to": "now",
                "queries": [
                    {
                        "refId": "A",
                        "expr": "up",
                        "datasource": {"type": "prometheus", "uid": "prom"},
                    }
                ],
            },
            self._sent_payload(call_the_api_mock),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_custom_time_range(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2, time="now-1h", to="now-5m")

        payload: dict = self._sent_payload(call_the_api_mock)
        self.assertEqual(("now-1h", "now-5m"), (payload["from"], payload["to"]))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_default_time_range(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        dashboard_json: dict = self._dashboard([panel])
        del dashboard_json["dashboard"]["time"]
        call_the_api_mock.side_effect = [dashboard_json, {"results": {"A": {}}}]

        dashboard.get_panel_data("dash", 2)

        payload: dict = self._sent_payload(call_the_api_mock)
        self.assertEqual(("now-6h", "now"), (payload["from"], payload["to"]))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_target_datasource_and_hidden_target(
        self, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"type": "datasource", "uid": "-- Mixed --"},
            "targets": [
                {"refId": "A", "datasource": {"uid": "loki"}, "expr": "{a=\"b\"}"},
                {"refId": "B", "datasource": {"uid": "prom"}, "hide": True},
            ],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        self.assertEqual(
            [{"refId": "A", "datasource": {"uid": "loki"}, "expr": "{a=\"b\"}"}],
            self._sent_payload(call_the_api_mock)["queries"],
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_inside_collapsed_row(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        row: dict = {
            "id": 1,
            "type": "row",
            "collapsed": True,
            "panels": [
                {
                    "id": 5,
                    "datasource": {"uid": "prom"},
                    "targets": [{"refId": "A", "expr": "up"}],
                }
            ],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([row]),
            {"results": {"A": {}}},
        ]

        self.assertEqual({"A": {}}, dashboard.get_panel_data("dash", 5))

    def test_get_panel_data_no_uid(self):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_not_found(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        call_the_api_mock.return_value = self._dashboard([{"id": 1, "targets": []}])

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_no_visible_targets(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "targets": [{"refId": "A", "hide": True}],
        }
        call_the_api_mock.return_value = self._dashboard([panel])

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_template_variable_datasource(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "${DS_PROMETHEUS}"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.return_value = self._dashboard([panel])

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_legacy_datasource_name_resolved(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": "Prometheus",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            self.DATASOURCES,
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        self.assertEqual(
            {"type": "prometheus", "uid": "prom"},
            self._sent_queries(call_the_api_mock)[0]["datasource"],
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_unknown_datasource_name(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": "Unknown",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [self._dashboard([panel]), self.DATASOURCES]

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_default_datasource(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        for reference in [None, "default", {"uid": "default"}]:
            with self.subTest(reference=reference):
                panel: dict = {"id": 2, "targets": [{"refId": "A", "expr": "up"}]}
                if reference is not None:
                    panel["datasource"] = reference
                call_the_api_mock.reset_mock()
                call_the_api_mock.side_effect = [
                    self._dashboard([panel]),
                    self.DATASOURCES,
                    {"results": {"A": {}}},
                ]

                dashboard.get_panel_data("dash", 2)

                self.assertEqual(
                    {"type": "loki", "uid": "loki"},
                    self._sent_queries(call_the_api_mock)[0]["datasource"],
                )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_no_default_datasource(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {"id": 2, "targets": [{"refId": "A", "expr": "up"}]}
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            [{"id": 1, "uid": "prom", "name": "Prometheus", "type": "prometheus"}],
        ]

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_datasource_template_variable(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        for reference, value in [
            ({"type": "prometheus", "uid": "${ds}"}, "prom"),
            ({"uid": "$ds"}, "Prometheus"),
            ("[[ds]]", "prom"),
            ("${ds:text}", ["prom"]),
        ]:
            with self.subTest(reference=reference, value=value):
                panel: dict = {
                    "id": 2,
                    "datasource": reference,
                    "targets": [{"refId": "A", "expr": "up"}],
                }
                dashboard_json: dict = self._dashboard([panel])
                dashboard_json["dashboard"]["templating"] = {
                    "list": [
                        {"name": "job", "type": "query", "current": {"value": "x"}},
                        {"name": "ds", "type": "datasource", "current": {"value": value}},
                    ]
                }
                call_the_api_mock.reset_mock()
                call_the_api_mock.side_effect = [
                    dashboard_json,
                    self.DATASOURCES,
                    {"results": {"A": {}}},
                ]

                dashboard.get_panel_data("dash", 2)

                self.assertEqual(
                    {"type": "prometheus", "uid": "prom"},
                    self._sent_queries(call_the_api_mock)[0]["datasource"],
                )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_mixed_panel_target_without_datasource(
        self, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"type": "datasource", "uid": "-- Mixed --"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.return_value = self._dashboard([panel])

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_hidden_target_used_by_expression(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        targets: list = [
            {"refId": "A", "expr": "up", "hide": True},
            {
                "refId": "B",
                "datasource": {"type": "__expr__", "uid": "__expr__"},
                "type": "math",
                "expression": "$A * 100",
            },
        ]
        panel: dict = {"id": 2, "datasource": {"uid": "prom"}, "targets": targets}
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"B": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        self.assertEqual(
            [
                {"refId": "A", "expr": "up", "hide": True, "datasource": {"uid": "prom"}},
                targets[1],
            ],
            self._sent_queries(call_the_api_mock),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_query_options(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "maxDataPoints": 500,
            "interval": "1m",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2, time="now-1h", to="now")

        query: dict = self._sent_queries(call_the_api_mock)[0]
        self.assertEqual((500, 60000), (query["maxDataPoints"], query["intervalMs"]))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_interval_from_max_data_points(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "maxDataPoints": 100,
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2, time="now-24h", to="now")

        query: dict = self._sent_queries(call_the_api_mock)[0]
        self.assertEqual((100, 864000), (query["maxDataPoints"], query["intervalMs"]))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_time_from(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "timeFrom": "1h",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        payload: dict = self._sent_payload(call_the_api_mock)
        self.assertEqual(("now-1h", "now"), (payload["from"], payload["to"]))

    @patch("grafana_api.dashboard.time_module.time", return_value=1700000000.0)
    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_time_shift(self, call_the_api_mock, _time_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "timeShift": "1d",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        payload: dict = self._sent_payload(call_the_api_mock)
        self.assertEqual(
            (
                str(1700000000000 - 86400000 - 86400000),
                str(1700000000000 - 86400000),
            ),
            (payload["from"], payload["to"]),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_time_shift_not_parsable(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "timeShift": "1d",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.return_value = self._dashboard([panel])

        with self.assertRaises(ValueError):
            dashboard.get_panel_data("dash", 2, time="now/d", to="now/d")

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_library_panel(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {"id": 2, "libraryPanel": {"uid": "lib", "name": "Library"}}
        library_model: dict = {
            "datasource": {"uid": "prom"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"result": {"uid": "lib", "model": library_model}},
            {"results": {"A": {}}},
        ]

        self.assertEqual({"A": {}}, dashboard.get_panel_data("dash", 2))
        self.assertEqual("/api/library-elements/lib", call_the_api_mock.call_args_list[1].args[0])
        self.assertEqual(
            [{"refId": "A", "expr": "up", "datasource": {"uid": "prom"}}],
            self._sent_queries(call_the_api_mock),
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_legacy_rows(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        dashboard_json: dict = self._dashboard([])
        del dashboard_json["dashboard"]["panels"]
        dashboard_json["dashboard"]["rows"] = [
            {
                "title": "Row",
                "panels": [
                    {
                        "id": 2,
                        "datasource": {"uid": "prom"},
                        "targets": [{"refId": "A", "expr": "up"}],
                    }
                ],
            }
        ]
        call_the_api_mock.side_effect = [dashboard_json, {"results": {"A": {}}}]

        self.assertEqual({"A": {}}, dashboard.get_panel_data("dash", 2))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_panel_id_as_string(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        self.assertEqual({"A": {}}, dashboard.get_panel_data("dash", "2"))

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_unsupported_datasource_reference(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        for reference in [5, {"uid": 5}, "-- Mixed --", {"uid": "-- Dashboard --"}]:
            with self.subTest(reference=reference):
                panel: dict = {
                    "id": 2,
                    "datasource": reference,
                    "targets": [{"refId": "A", "expr": "up"}],
                }
                call_the_api_mock.side_effect = None
                call_the_api_mock.return_value = self._dashboard([panel])

                with self.assertRaises(ValueError):
                    dashboard.get_panel_data("dash", 2)

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_special_legacy_datasource_names(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        for reference, expected in [
            ("-- Grafana --", {"type": "datasource", "uid": "grafana"}),
            ("__expr__", {"type": "__expr__", "uid": "__expr__"}),
        ]:
            with self.subTest(reference=reference):
                panel: dict = {
                    "id": 2,
                    "datasource": reference,
                    "targets": [{"refId": "A"}],
                }
                call_the_api_mock.reset_mock()
                call_the_api_mock.side_effect = [
                    self._dashboard([panel]),
                    {"results": {"A": {}}},
                ]

                dashboard.get_panel_data("dash", 2)

                self.assertEqual(
                    expected, self._sent_queries(call_the_api_mock)[0]["datasource"]
                )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_empty_datasource_variable_uses_default(
        self, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "${ds}"},
            "targets": [{"refId": "A", "expr": "up"}],
        }
        dashboard_json: dict = self._dashboard([panel])
        dashboard_json["dashboard"]["templating"] = {
            "list": [{"name": "ds", "type": "datasource", "current": {"value": []}}]
        }
        call_the_api_mock.side_effect = [
            dashboard_json,
            self.DATASOURCES,
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2)

        self.assertEqual(
            {"type": "loki", "uid": "loki"},
            self._sent_queries(call_the_api_mock)[0]["datasource"],
        )

    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_not_parsable_query_options(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "maxDataPoints": 100,
            "interval": "$__interval",
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2, time="now/d", to="now-1x")

        query: dict = self._sent_queries(call_the_api_mock)[0]
        self.assertEqual(100, query["maxDataPoints"])
        self.assertNotIn("intervalMs", query)
    @patch("grafana_api.api.Api.call_the_api")
    def test_get_panel_data_epoch_time_range(self, call_the_api_mock):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        panel: dict = {
            "id": 2,
            "datasource": {"uid": "prom"},
            "maxDataPoints": 100,
            "targets": [{"refId": "A", "expr": "up"}],
        }
        call_the_api_mock.side_effect = [
            self._dashboard([panel]),
            {"results": {"A": {}}},
        ]

        dashboard.get_panel_data("dash", 2, time=1700000000000, to=1700000060000)

        payload: dict = self._sent_payload(call_the_api_mock)
        self.assertEqual(
            ("1700000000000", "1700000060000"), (payload["from"], payload["to"])
        )
        self.assertEqual(600, payload["queries"][0]["intervalMs"])

class DashboardSearchTestCase(TestCase):
    @patch("grafana_api.api.Api.call_the_api")
    @patch("grafana_api.folder.Folder.get_folder_uid_by_dashboard_path")
    def test_get_dashboard_uid_and_id_by_name_and_folder_encodes_query(
        self, folder_uid_by_dashboard_path_mock, call_the_api_mock
    ):
        model: APIModel = APIModel(host=MagicMock(), token=MagicMock())
        dashboard: Dashboard = Dashboard(grafana_api_model=model)

        folder_uid_by_dashboard_path_mock.return_value = "folder"
        call_the_api_mock.return_value = [{"uid": "a", "title": "A&B #1", "id": 1}]

        self.assertEqual(
            {"uid": "a", "id": 1},
            dashboard.get_dashboard_uid_and_id_by_name_and_folder("A&B #1", "test"),
        )
        self.assertEqual(
            "/api/search?folderUIDs=folder&query=A%26B+%231&type=dash-db",
            call_the_api_mock.call_args.args[0],
        )
