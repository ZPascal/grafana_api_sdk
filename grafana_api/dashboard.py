import json
import logging
import re
import time as time_module
from typing import Any, Optional, Union

import httpx

from .model import APIModel, APIEndpoints, RequestsMethods, PublicDashboard
from .folder import Folder
from .datasource import Datasource, TEMPLATE_VARIABLE_PATTERN
from .library import Library
from .api import Api

EXPRESSION_DATASOURCE_UID: str = "__expr__"
DURATION_UNITS_MS: dict = {
    "ms": 1,
    "s": 1000,
    "m": 60 * 1000,
    "h": 60 * 60 * 1000,
    "d": 24 * 60 * 60 * 1000,
    "w": 7 * 24 * 60 * 60 * 1000,
    "M": 30 * 24 * 60 * 60 * 1000,
    "y": 365 * 24 * 60 * 60 * 1000,
}
DURATION_PATTERN: re.Pattern = re.compile(r"^(\d+)(ms|s|m|h|d|w|M|y)$")


class Dashboard:
    """The class includes all necessary methods to access the Grafana dashboard API endpoints.

    Args:
        grafana_api_model (APIModel): Inject a Grafana API model object that includes all necessary values and information

    Attributes:
        grafana_api_model (APIModel): This is where we store the grafana_api_model

    """

    def __init__(self, grafana_api_model: APIModel):
        self.grafana_api_model = grafana_api_model

    def create_or_update_dashboard(
        self,
        dashboard_path: str,
        dashboard_json: dict,
        message: str,
        overwrite: bool = False,
    ):
        """The method includes a functionality to create the specified dashboard.

        Args:
            dashboard_path (str): Specify the dashboard path in which the dashboard is to be placed
            dashboard_json (dict): Specify the inserted dashboard as dict
            message (str): Specify the message that should be injected as commit message inside the dashboard
            overwrite (bool): Should the already existing dashboard be overwritten (default False)

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if len(dashboard_path) != 0 and dashboard_json != {} and len(message) != 0:
            folder_uid: str = Folder(
                self.grafana_api_model
            ).get_folder_uid_by_dashboard_path(dashboard_path)

            dashboard_json_complete: dict = {
                "dashboard": dashboard_json,
                "message": message,
                "overwrite": overwrite,
            }
            if folder_uid is not None:
                dashboard_json_complete["folderUid"] = folder_uid

            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/db",
                RequestsMethods.POST,
                json.dumps(dashboard_json_complete),
            )

            if api_call.get("status") != "success":
                logging.error(f"Check the error: {api_call}.")
                raise Exception
            else:
                logging.info("You successfully deployed the dashboard.")
        else:
            logging.error(
                "There is no dashboard_path or dashboard_json or message defined."
            )
            raise ValueError

    def delete_dashboard_by_name_and_path(
        self, dashboard_name: str, dashboard_path: str
    ):
        """The method includes a functionality to delete the specified dashboard inside the model.

        Args:
            dashboard_name (str): Specify the dashboard name of the deleted dashboard
            dashboard_path (str): Specify the dashboard path in which the dashboard is to be placed

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if len(dashboard_name) != 0 and len(dashboard_path) != 0:
            dashboard_uid: dict = self.get_dashboard_uid_and_id_by_name_and_folder(
                dashboard_name, dashboard_path
            )

            if dashboard_uid:
                api_call: dict = Api(self.grafana_api_model).call_the_api(
                    f"{APIEndpoints.DASHBOARDS.value}/uid/{dashboard_uid.get('uid')}",
                    RequestsMethods.DELETE,
                )

                if f"Dashboard {dashboard_name} deleted" != api_call.get("message"):
                    logging.error(f"Please, check the error: {api_call}.")
                    raise Exception
                else:
                    logging.info("You successfully destroyed the dashboard.")
            else:
                logging.error("Nothing to delete. There is no dashboard available.")
                raise ValueError
        else:
            logging.error("There is no dashboard_name or dashboard_path defined.")
            raise ValueError

    def get_dashboard_by_uid(self, uid: str) -> dict:
        """The method includes a functionality to get the dashboard from the specified uid.

        Args:
            uid (str): Specify the uid of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the dashboard

        """
        if len(uid) != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}"
            )

            if api_call.get("dashboard") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard uid defined.")
            raise ValueError

    def get_panel_data(
        self,
        dashboard_uid: str,
        panel_id: Union[int, str],
        time: Optional[Union[str, int]] = None,
        to: Optional[Union[str, int]] = None,
    ) -> dict:
        """The method includes a functionality to get the data of a dashboard panel, like the Grafana panel inspector (Inspect > Data).

        Grafana has no dedicated endpoint for the panel data. The method gets the dashboard, extracts the queries (targets) of the specified panel and executes them against the datasource query endpoint.

        The datasource of the panel is used for every target without an own datasource. Missing datasources and "default" use the default datasource of the organization. Legacy datasource names and datasource template variables (e.g. ${datasource}) are resolved by the current value of the variable inside the dashboard.
        Hidden targets are skipped, except the panel contains expressions that can depend on them. Library panels, panels inside rows and the panel options maxDataPoints, min interval, relative time (timeFrom) and time shift (timeShift) are supported.
        Template variables inside the queries (e.g. $instance) are not resolved. The time shift requires an epoch or now-<duration> time range, months and years are calculated as 30 and 365 days.

        Args:
            dashboard_uid (str): Specify the uid of the dashboard
            panel_id (Union[int, str]): Specify the id of the panel e.g. the viewPanel value of the panel URL
            time (Union[str, int]): Specify the start of the time range as epoch timestamp in milliseconds or relative using Grafana time units e.g. now-1h (default the time range of the dashboard or now-6h)
            to (Union[str, int]): Specify the end of the time range as epoch timestamp in milliseconds or relative using Grafana time units e.g. now (default the time range of the dashboard or now)

        Required Permissions:
            Action: dashboards:read, datasources:query, datasources:read (only to resolve default, named or variable datasources), library.panels:read (only for library panels)
            Scope: [dashboards:*, dashboards:uid:*, folders:*, folders:uid:*, datasources:*, datasources:uid:*]

        Raises:
            ValueError: Missed specifying a necessary value, the panel was not found, the datasource of a query can not be resolved or the time range can not be shifted
            Exception: Unspecified error by executing the API call or all panel queries failed

        Returns:
            api_call (dict): Returns the results of the panel queries grouped by the refId

        """
        if len(dashboard_uid) != 0:
            dashboard_json: dict = self.get_dashboard_by_uid(dashboard_uid).get(
                "dashboard"
            )
            panel: Optional[dict] = self._find_panel(
                dashboard_json.get("panels", []) + dashboard_json.get("rows", []),
                panel_id,
            )

            if panel is None:
                logging.error(
                    f"There is no panel with the id {panel_id} inside the dashboard {dashboard_uid}."
                )
                raise ValueError

            if panel.get("libraryPanel") is not None and "targets" not in panel:
                panel = (
                    Library(self.grafana_api_model)
                    .get_library_element_by_uid(panel["libraryPanel"].get("uid", ""))
                    .get("result", {})
                    .get("model", {})
                )

            targets: list = panel.get("targets", [])
            if not any(not target.get("hide") for target in targets):
                logging.error(f"There are no visible queries inside the panel {panel_id}.")
                raise ValueError

            # Expressions can reference hidden queries. Grafana sends them and drops their results.
            if not any(
                self._is_expression_datasource(target.get("datasource"))
                for target in targets
            ):
                targets = [target for target in targets if not target.get("hide")]

            time_range: dict = dashboard_json.get("time") or {}
            time_from, time_to = self._get_panel_time_range(
                panel,
                str(time or time_range.get("from", "now-6h")),
                str(to or time_range.get("to", "now")),
            )
            query_options: dict = self._get_panel_query_options(
                panel, time_from, time_to
            )

            datasource_resolver: _PanelDatasourceResolver = _PanelDatasourceResolver(
                self.grafana_api_model,
                (dashboard_json.get("templating") or {}).get("list", []),
            )
            queries: list = [
                {
                    **target,
                    **query_options,
                    "datasource": datasource_resolver.resolve(
                        target.get("datasource") or panel.get("datasource")
                    ),
                }
                for target in targets
            ]

            return Datasource(self.grafana_api_model).query_datasources(
                time_from, time_to, queries
            )
        else:
            logging.error("There is no dashboard uid defined.")
            raise ValueError

    @staticmethod
    def _find_panel(panels: list, panel_id: Union[int, str]) -> Optional[dict]:
        """The method includes a functionality to find a panel by the id, including panels inside rows.

        Args:
            panels (list): Specify the panels or legacy rows of the dashboard
            panel_id (Union[int, str]): Specify the id of the panel

        Returns:
            panel (Optional[dict]): Returns the panel or None if the panel was not found

        """
        for panel in panels:
            if panel.get("id") is not None and str(panel.get("id")) == str(panel_id):
                return panel

            nested_panel: Optional[dict] = Dashboard._find_panel(
                panel.get("panels", []), panel_id
            )
            if nested_panel is not None:
                return nested_panel

        return None

    @staticmethod
    def _is_expression_datasource(datasource: Any) -> bool:
        """The method includes a functionality to check if a datasource reference is a Grafana server side expression.

        Args:
            datasource (Any): Specify the datasource reference

        Returns:
            result (bool): Returns True if the reference is an expression

        """
        if isinstance(datasource, dict):
            return EXPRESSION_DATASOURCE_UID in (
                datasource.get("uid"),
                datasource.get("type"),
            )
        return datasource == EXPRESSION_DATASOURCE_UID

    @staticmethod
    def _get_panel_time_range(
        panel: dict, time_from: str, time_to: str
    ) -> tuple:
        """The method includes a functionality to apply the relative time (timeFrom) and the time shift (timeShift) of a panel.

        Args:
            panel (dict): Specify the panel
            time_from (str): Specify the start of the time range
            time_to (str): Specify the end of the time range

        Raises:
            ValueError: The time shift or the time range can not be parsed

        Returns:
            time_range (tuple): Returns the start and the end of the time range

        """
        relative_time: Optional[str] = panel.get("timeFrom")
        if relative_time:
            time_from = (
                relative_time
                if relative_time.startswith("now")
                else f"now-{relative_time}"
            )
            time_to = "now"

        time_shift: Optional[str] = panel.get("timeShift")
        if time_shift:
            now_ms: int = int(time_module.time() * 1000)
            shift_ms: Optional[int] = Dashboard._parse_duration_ms(time_shift)
            from_ms: Optional[int] = Dashboard._parse_time_ms(time_from, now_ms)
            to_ms: Optional[int] = Dashboard._parse_time_ms(time_to, now_ms)

            if shift_ms is None or from_ms is None or to_ms is None:
                logging.error(
                    f"The time shift {time_shift} can not be applied to the time range {time_from} - {time_to}."
                )
                raise ValueError

            return str(from_ms - shift_ms), str(to_ms - shift_ms)

        return time_from, time_to

    @staticmethod
    def _get_panel_query_options(panel: dict, time_from: str, time_to: str) -> dict:
        """The method includes a functionality to get the query options maxDataPoints and intervalMs of a panel.

        The interval is calculated like Grafana as the time range divided by the max data points, but at least the min interval of the panel.

        Args:
            panel (dict): Specify the panel
            time_from (str): Specify the start of the time range
            time_to (str): Specify the end of the time range

        Returns:
            query_options (dict): Returns the query options. Options without a panel value are not included

        """
        query_options: dict = {}
        max_data_points: Any = panel.get("maxDataPoints")
        if isinstance(max_data_points, int) and max_data_points > 0:
            query_options["maxDataPoints"] = max_data_points
        else:
            max_data_points = None

        intervals: list = []
        if panel.get("interval"):
            min_interval_ms: Optional[int] = Dashboard._parse_duration_ms(
                panel.get("interval")
            )
            if min_interval_ms is not None:
                intervals.append(min_interval_ms)

        if max_data_points is not None:
            now_ms: int = int(time_module.time() * 1000)
            from_ms: Optional[int] = Dashboard._parse_time_ms(time_from, now_ms)
            to_ms: Optional[int] = Dashboard._parse_time_ms(time_to, now_ms)
            if from_ms is not None and to_ms is not None and to_ms > from_ms:
                intervals.append((to_ms - from_ms) // max_data_points)

        if intervals:
            query_options["intervalMs"] = max(intervals)

        return query_options

    @staticmethod
    def _parse_duration_ms(duration: str) -> Optional[int]:
        """The method includes a functionality to parse a Grafana duration e.g. 1h into milliseconds.

        Args:
            duration (str): Specify the duration

        Returns:
            duration (Optional[int]): Returns the duration in milliseconds or None if the duration can not be parsed

        """
        match: Optional[re.Match] = DURATION_PATTERN.match(str(duration).strip())
        if match is None:
            return None
        return int(match.group(1)) * DURATION_UNITS_MS[match.group(2)]

    @staticmethod
    def _parse_time_ms(value: str, now_ms: int) -> Optional[int]:
        """The method includes a functionality to parse a Grafana time e.g. now-1h or an epoch timestamp into epoch milliseconds.

        Args:
            value (str): Specify the time
            now_ms (int): Specify the current time as epoch milliseconds

        Returns:
            time (Optional[int]): Returns the time as epoch milliseconds or None if the time can not be parsed

        """
        if value.isdigit():
            return int(value)
        elif value == "now":
            return now_ms
        elif value.startswith("now-"):
            duration_ms: Optional[int] = Dashboard._parse_duration_ms(value[4:])
            if duration_ms is not None:
                return now_ms - duration_ms
        return None

    def get_dashboard_home(self) -> dict:
        """The method includes a functionality to get the home dashboard.

        Raises:
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the home dashboard

        """
        api_call: dict = Api(self.grafana_api_model).call_the_api(
            f"{APIEndpoints.DASHBOARDS.value}/home"
        )

        if api_call.get("dashboard") is None:
            logging.error(f"Please, check the error: {api_call}.")
            raise Exception
        else:
            return api_call

    def get_dashboard_tags(self) -> list:
        """The method includes a functionality to get the all tags of all dashboards.

        Raises:
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns all dashboard tags

        """
        api_call: list = Api(self.grafana_api_model).call_the_api(
            f"{APIEndpoints.DASHBOARDS.value}/tags"
        )

        if api_call == [] or api_call[0].get("term") is None:
            logging.error(f"Please, check the error: {api_call}.")
            raise Exception
        else:
            return api_call

    def get_dashboard_uid_and_id_by_name_and_folder(
        self, dashboard_name: str, dashboard_path: str
    ) -> dict:
        """The method includes a functionality to extract the dashboard uid specified inside the model.

        Args:
            dashboard_name (str): Specify the dashboard name of the dashboard
            dashboard_path (str): Specify the dashboard path of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the dashboard uid and the id

        """
        if len(dashboard_name) != 0 and len(dashboard_path) != 0:
            folder_uid: str = Folder(
                self.grafana_api_model
            ).get_folder_uid_by_dashboard_path(dashboard_path)

            query_parameters: dict = {"query": dashboard_name, "type": "dash-db"}
            if folder_uid is not None:
                query_parameters = {"folderUIDs": folder_uid, **query_parameters}

            search_query: str = (
                f"{APIEndpoints.SEARCH.value}?{httpx.QueryParams(query_parameters)}"
            )
            dashboard_meta: list = Api(self.grafana_api_model).call_the_api(
                search_query
            )

            for dashboard_meta_object in dashboard_meta:
                if dashboard_meta_object.get("title") is not None:
                    if dashboard_meta_object.get("title") == dashboard_name:
                        if (
                            dashboard_meta_object.get("uid") is not None
                            and dashboard_meta_object.get("id") is not None
                        ):
                            return {
                                    "uid": dashboard_meta_object.get("uid"),
                                    "id": dashboard_meta_object.get("id"),
                                }
                        else:
                            logging.error("There is no uid or id defined.")
                            raise ValueError
                else:
                    logging.error("There is no title defined.")
                    raise ValueError
        else:
            logging.error("There is no dashboard_name or dashboard_path defined.")
            raise ValueError

    def get_dashboard_permissions(self, id: int) -> list:
        """The method includes a functionality to extract the dashboard permissions based on the specified id.

        Args:
            id (int): Specify the id of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns the dashboard permissions of a dashboard as list

        """
        if id != 0:
            api_call: list = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/id/{id}/permissions"
            )

            if api_call == [] or api_call[0].get("role") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard id defined.")
            raise ValueError

    def get_dashboard_permissions_by_uid(self, uid: str) -> list:
        """The method includes a functionality to extract the dashboard permissions based on the specified uid.

        Args:
            uid (str): Specify the uid of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns the dashboard permissions of a dashboard as list

        """
        if len(uid) != 0:
            api_call: list = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}/permissions"
            )

            if api_call == [] or api_call[0].get("role") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard uid defined.")
            raise ValueError

    def update_dashboard_permissions(self, id: int, permission_json: dict):
        """The method includes a functionality to update the dashboard permissions based on the specified id and the permission json document.

        Args:
            id (int): Specify the id of the dashboard
            permission_json (dict): Specify the inserted permissions as dict

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if id != 0 and len(permission_json) != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/id/{id}/permissions",
                RequestsMethods.POST,
                json.dumps(permission_json),
            )

            if api_call.get("message") != "Dashboard permissions updated":
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                logging.info("You successfully modified the dashboard permissions.")
        else:
            logging.error("There is no dashboard id or permission json defined.")
            raise ValueError

    def update_dashboard_permissions_by_uid(self, uid: str, permission_json: dict):
        """The method includes a functionality to update the dashboard permissions based on the specified uid and the permission json document.

        Args:
            uid (str): Specify the uid of the dashboard
            permission_json (dict): Specify the inserted permissions as dict

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if len(uid) != 0 and len(permission_json) != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}/permissions",
                RequestsMethods.POST,
                json.dumps(permission_json),
            )

            if api_call.get("message") != "Dashboard permissions updated":
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                logging.info("You successfully modified the dashboard permissions.")
        else:
            logging.error("There is no dashboard uid or permission json defined.")
            raise ValueError

    def get_dashboard_versions(self, id: int) -> list:
        """The method includes a functionality to extract the versions of a dashboard based on the specified id.

        Args:
            id (int): Specify the id of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns all dashboard versions of a dashboard as list

        """
        if id != 0:
            api_call: list = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/id/{id}/versions",
            )

            if api_call == [] or api_call[0].get("id") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard id defined.")
            raise ValueError

    def get_dashboard_versions_by_uid(self, uid: str) -> list:
        """The method includes a functionality to extract the versions of a dashboard based on the specified uid.

        Args:
            uid (str): Specify the id of the dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns all dashboard versions of a dashboard as list

        """
        if len(uid) != 0:
            api_call: list = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}/versions",
            )

            if api_call == [] or api_call[0].get("uid") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard uid defined.")
            raise ValueError

    def get_dashboard_version(self, id: int, version_id: int) -> dict:
        """The method includes a functionality to extract a specified version of a dashboard based on the specified dashboard id and a version_id of the dashboard.

        Args:
            id (int): Specify the id of the dashboard
            version_id (int): Specify the version_id of a dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns a dashboard version of a dashboard as dict

        """
        if id != 0 and version_id != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/id/{id}/versions/{version_id}",
            )

            if api_call == {} or api_call.get("id") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard id or version_id defined.")
            raise ValueError

    def get_dashboard_version_by_uid(self, uid: str, version_id: int) -> dict:
        """The method includes a functionality to extract a specified version of a dashboard based on the specified dashboard uid and a version_id of the dashboard.

        Args:
            uid (str): Specify the uid of the dashboard
            version_id (int): Specify the version_id of a dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (list): Returns a dashboard version of a dashboard as dict

        """
        if len(uid) != 0 and version_id != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}/versions/{version_id}",
            )

            if api_call == {} or api_call.get("uid") is None:
                logging.error(f"Please, check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard uid or version_id defined.")
            raise ValueError

    def restore_dashboard_version(self, id: int, version: dict):
        """The method includes a functionality to restore a specified version of a dashboard based on the specified dashboard id and a version as dict of the dashboard.

        Args:
            id (int): Specify the id of the dashboard
            version (dict): Specify the version_id of a dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if id != 0 and version != {}:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/id/{id}/restore",
                RequestsMethods.POST,
                json.dumps(version),
            )

            if (
                api_call.get("status") != "success"
                or api_call.get("message") is not None
            ):
                logging.error(f"Check the error: {api_call}.")
                raise Exception
            else:
                logging.info("You successfully restored the dashboard.")
        else:
            logging.error("There is no dashboard id or version_id defined.")
            raise ValueError

    def restore_dashboard_version_by_uid(self, uid: str, version: dict):
        """The method includes a functionality to restore a specified version of a dashboard based on the specified dashboard uid and a version as dict of the dashboard.

        Args:
            uid (str): Specify the uid of the dashboard
            version (dict): Specify the version_id of a dashboard

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if len(uid) != 0 and version != {}:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{uid}/restore",
                RequestsMethods.POST,
                json.dumps(version),
            )

            if (
                api_call.get("status") != "success"
                or api_call.get("message") is not None
            ):
                logging.error(f"Check the error: {api_call}.")
                raise Exception
            else:
                logging.info("You successfully restored the dashboard.")
        else:
            logging.error("There is no dashboard uid or version_id defined.")
            raise ValueError

    def calculate_dashboard_diff(
        self,
        dashboard_id_and_version_base: dict,
        dashboard_id_and_version_new: dict,
        diff_type: str = "json",
    ) -> str:
        """The method includes a functionality to calculate the diff of specified versions of a dashboard based on the specified dashboard uid and the selected version of the base dashboard and the new dashboard and the diff type (basic or json).

        Args:
            dashboard_id_and_version_base (dict): Specify the version and id of the base dashboard
            dashboard_id_and_version_new (dict): Specify the version and id of the new dashboard
            diff_type (str): Specify the diff type (basic or json) (default json)

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (str): Returns the difference of the two specified dashboards

        """
        possible_diff_types: list = ["basic", "json"]

        if diff_type.lower() in possible_diff_types:
            if (
                dashboard_id_and_version_base != {}
                and dashboard_id_and_version_new != 0
            ):
                diff_object: dict = {}
                diff_object.update({"base": dashboard_id_and_version_base})
                diff_object.update({"new": dashboard_id_and_version_new})
                diff_object.update({"diffType": diff_type.lower()})

                api_call: any = Api(self.grafana_api_model).call_the_api(
                    f"{APIEndpoints.DASHBOARDS.value}/calculate-diff",
                    RequestsMethods.POST,
                    json.dumps(diff_object),
                )

                if api_call.status_code != 200:
                    logging.error(f"Check the error: {api_call.text}.")
                    raise Exception
                else:
                    return api_call.text
            else:
                logging.error(
                    "There is no dashboard_uid_and_version_base or dashboard_uid_and_version_new defined."
                )
                raise ValueError
        else:
            logging.error(
                f"The diff_type: {diff_type.lower()} is not valid. Please specify a valid value."
            )
            raise ValueError

    def get_public_dashboards(self, per_page: int = None, page: int = None) -> dict:
        """The method includes a functionality to get all public available dashboards.

        Required Permissions:
            Action: dashboards:read
            Scope: dashboards:uid:<dashboard UID>

        Args:
            per_page (int): Specify the value per page size
            page (int): Specify the page

        Raises:
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns all public available dashboards

        """
        optional_parts: str = "?"

        if per_page is not None:
            optional_parts += f"perpage={per_page}"

        if page is not None:
            if len(optional_parts) > 1:
                optional_parts += "&"

            optional_parts += f"page={page}"

        if len(optional_parts) == 1:
            optional_parts: str = ""

        api_call: dict = Api(self.grafana_api_model).call_the_api(
            f"{APIEndpoints.DASHBOARDS.value}/public-dashboards{optional_parts}",
        )

        if isinstance(api_call, dict) is False or api_call == {}:
            logging.error(f"Check the error: {api_call}.")
            raise Exception
        else:
            return api_call

    def get_public_dashboard_by_uid(
        self,
        dashboard_uid: str,
    ) -> dict:
        """The method includes a functionality to get a public available dashboard specified by dashboard_uid.

        Required Permissions:
            Action: dashboards:read
            Scope: dashboards:uid:<dashboard UID>

        Args:
            dashboard_uid (str): Specify the dashboard_uid

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the corresponding public available dashboard

        """
        if dashboard_uid is not None and len(dashboard_uid) != 0:
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{dashboard_uid}/public-dashboards",
            )

            if isinstance(api_call, dict) is False or api_call == {}:
                logging.error(f"Check the error: {api_call}.")
                raise Exception
            else:
                return api_call
        else:
            logging.error("There is no dashboard uid defined.")
            raise ValueError

    def create_public_dashboard(
        self, dashboard_uid: str, public_dashboard: Optional[PublicDashboard] = None
    ) -> dict:
        """The method includes a functionality to create a public available dashboard.

        Required Permissions:
            Action: dashboards.public:write
            Scope: dashboards:uid:<dashboard UID>

        Args:
            dashboard_uid (str): Specify the dashboard_uid
            public_dashboard (PublicDashboard): Specify the optional public dashboard object

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the corresponding public available dashboard

        """
        if public_dashboard is None:
            public_dashboard = PublicDashboard()
        if (
            dashboard_uid is not None
            and len(dashboard_uid) != 0
            and public_dashboard is not None
        ):
            public_dashboard_result: dict = {
                    "uid": public_dashboard.uid,
                    "accessToken": public_dashboard.access_token,
                    "timeSelectionEnabled": public_dashboard.time_selection_enabled,
                    "isEnabled": public_dashboard.is_enabled,
                    "annotationsEnabled": public_dashboard.annotations_enabled,
                    "share": public_dashboard.share,
                }

            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{dashboard_uid}/public-dashboards",
                RequestsMethods.POST,
                json.dumps(public_dashboard_result),
                response_status_code=True,
            )

            status_code: int = api_call.get("status")
            public_dashboard_status_dict: dict = {
                    400: "Dashboard is already public.",
                    401: "Unauthorized.",
                    403: "Access denied.",
                    404: "Dashboard not found.",
                }

            if status_code == 200 and (
                isinstance(api_call, dict) is True or api_call != {}
            ):
                return api_call
            elif 400 <= status_code <= 404:
                logging.error(public_dashboard_status_dict.get(status_code))
                raise Exception
        else:
            logging.error("There is no dashboard uid or public dashboard defined.")
            raise ValueError

    def update_public_dashboard(
        self,
        dashboard_uid: str,
        public_dashboard_uid: str,
        time_selection_enabled: bool = None,
        is_enabled: bool = None,
        annotations_enabled: bool = None,
        share: str = None,
    ) -> dict:
        """The method includes a functionality to update a public available dashboard.

        Required Permissions:
            Action: dashboards.public:write
            Scope: dashboards:uid:<dashboard UID>

        Args:
            dashboard_uid (str): Specify the dashboard_uid
            public_dashboard_uid (str): Specify the public_dashboard_uid
            time_selection_enabled (bool): Specify the optional enablement of the time picker inside the public dashboard (default None)
            is_enabled (bool): Specify the optional enablement of the public dashboard (default None)
            annotations_enabled (bool): Specify the optional enablement of the annotations inside the public dashboard (default None)
            share (str): Specify the optional share mode of the public dashboard (default None)

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            api_call (dict): Returns the corresponding public available dashboard

        """
        if (
            dashboard_uid is not None
            and len(dashboard_uid) != 0
            and public_dashboard_uid is not None
            and len(public_dashboard_uid) != 0
        ):
            public_dashboard_result: dict = {}

            if time_selection_enabled is not None:
                public_dashboard_result.update(
                    {"timeSelectionEnabled": time_selection_enabled}
                )

            if is_enabled is not None:
                public_dashboard_result.update({"isEnabled": is_enabled})

            if annotations_enabled is not None:
                public_dashboard_result.update(
                    {"annotationsEnabled": annotations_enabled}
                )

            if share is not None:
                public_dashboard_result.update({"share": share})

            if public_dashboard_result == {}:
                logging.error(
                    "There is no values for the update of the public dashboard defined."
                )
                raise ValueError

            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{dashboard_uid}/public-dashboards/{public_dashboard_uid}",
                RequestsMethods.PATCH,
                json.dumps(public_dashboard_result),
                response_status_code=True,
            )

            status_code: int = api_call.get("status")
            public_dashboard_status_dict: dict = {
                    400: "Dashboard is already public.",
                    401: "Unauthorized.",
                    403: "Access denied.",
                    404: "Public dashboard not found.",
                }

            if status_code == 200 and (
                isinstance(api_call, dict) is True or api_call != {}
            ):
                return api_call
            elif 400 <= status_code <= 404:
                logging.error(public_dashboard_status_dict.get(status_code))
                raise Exception
        else:
            logging.error("There is no dashboard uid or public dashboard defined.")
            raise ValueError

    def delete_public_dashboard(
        self,
        dashboard_uid: str,
        public_dashboard_uid: str,
    ):
        """The method includes a functionality to delete a public available dashboard.

        Required Permissions:
            Action: dashboards.public:write
            Scope: dashboards:uid:<dashboard UID>

        Args:
            dashboard_uid (str): Specify the dashboard_uid
            public_dashboard_uid (str): Specify the public_dashboard_uid

        Raises:
            ValueError: Missed specifying a necessary value
            Exception: Unspecified error by executing the API call

        Returns:
            None

        """
        if (
            dashboard_uid is not None
            and len(dashboard_uid) != 0
            and public_dashboard_uid is not None
            and len(public_dashboard_uid) != 0
        ):
            api_call: dict = Api(self.grafana_api_model).call_the_api(
                f"{APIEndpoints.DASHBOARDS.value}/uid/{dashboard_uid}/public-dashboards/{public_dashboard_uid}",
                RequestsMethods.DELETE,
                response_status_code=True,
            )

            status_code: int = api_call.get("status")
            public_dashboard_status_dict: dict = {
                    401: "Unauthorized.",
                    403: "Access denied.",
                }

            if status_code == 200:
                logging.info("You successfully deleted the public dashboard.")
            elif 401 <= status_code <= 403:
                logging.error(public_dashboard_status_dict.get(status_code))
                raise Exception
        else:
            logging.error("There is no dashboard uid or public dashboard defined.")
            raise ValueError


class _PanelDatasourceResolver:
    """The class includes the functionality to resolve the datasource reference of a panel query into a datasource uid.

    The datasources of the organization are only requested if a reference needs to be looked up.

    Args:
        grafana_api_model (APIModel): Inject a Grafana API model object that includes all necessary values and information
        template_variables (list): Specify the template variables of the dashboard (templating.list)

    Attributes:
        grafana_api_model (APIModel): This is where we store the grafana_api_model
        datasource_variables (dict): This is where we store the current values of the datasource template variables

    """

    def __init__(self, grafana_api_model: APIModel, template_variables: list):
        self.grafana_api_model = grafana_api_model
        self.datasource_variables: dict = {
            variable.get("name"): (variable.get("current") or {}).get("value")
            for variable in template_variables
            if variable.get("type") == "datasource"
        }
        self._datasources: Optional[list] = None

    def resolve(self, reference: Any) -> dict:
        """The method includes a functionality to resolve a datasource reference.

        Args:
            reference (Any): Specify the datasource reference of the target or the panel. It can be a dict with a uid, a legacy datasource name, a template variable or None

        Raises:
            ValueError: The datasource reference can not be resolved

        Returns:
            datasource (dict): Returns the datasource reference with a concrete uid. Grafana pseudo datasources are returned unchanged and rejected by the query

        """
        if isinstance(reference, dict):
            key: Any = reference.get("uid")
            if (
                isinstance(key, str)
                and len(key) != 0
                and key != "default"
                and TEMPLATE_VARIABLE_PATTERN.match(key) is None
            ):
                return reference
        elif reference is None or isinstance(reference, str):
            key = reference
        else:
            logging.error(f"The datasource reference {reference} is not supported.")
            raise ValueError

        if isinstance(key, str):
            variable: Optional[re.Match] = TEMPLATE_VARIABLE_PATTERN.match(key)
            if variable is not None:
                key = self._get_variable_value(
                    next(name for name in variable.groups() if name is not None)
                )

        if key is not None and not isinstance(key, str):
            logging.error(f"The datasource reference {reference} is not supported.")
            raise ValueError
        elif not key or key == "default":
            return self._to_reference(self._find_datasource("isDefault", True))
        elif key == EXPRESSION_DATASOURCE_UID:
            return {"type": EXPRESSION_DATASOURCE_UID, "uid": EXPRESSION_DATASOURCE_UID}
        elif key == "-- Grafana --":
            return {"type": "datasource", "uid": "grafana"}
        elif key.startswith("--"):
            return {"type": "datasource", "uid": key}

        return self._to_reference(
            self._find_datasource("uid", key) or self._find_datasource("name", key)
        )

    def _get_variable_value(self, name: str) -> Any:
        """The method includes a functionality to get the current value of a datasource template variable.

        Args:
            name (str): Specify the name of the template variable

        Raises:
            ValueError: The template variable is not a datasource variable of the dashboard

        Returns:
            value (Any): Returns the current value of the variable (uid or name of the datasource)

        """
        if name not in self.datasource_variables:
            logging.error(
                f"The template variable {name} is no datasource variable of the dashboard and can not be resolved."
            )
            raise ValueError

        value: Any = self.datasource_variables.get(name)
        if isinstance(value, list):
            value = value[0] if len(value) != 0 else None
        return value

    def _find_datasource(self, key: str, value: Any) -> Optional[dict]:
        """The method includes a functionality to find a datasource of the organization by a key.

        Args:
            key (str): Specify the key of the datasource e.g. uid, name or isDefault
            value (Any): Specify the expected value

        Returns:
            datasource (Optional[dict]): Returns the datasource or None if no datasource matches

        """
        if self._datasources is None:
            self._datasources = Datasource(self.grafana_api_model).get_all_datasources()

        return next(
            (
                datasource
                for datasource in self._datasources
                if datasource.get(key) == value
            ),
            None,
        )

    @staticmethod
    def _to_reference(datasource: Optional[dict]) -> dict:
        """The method includes a functionality to convert a datasource into a datasource reference.

        Args:
            datasource (Optional[dict]): Specify the datasource

        Raises:
            ValueError: The datasource was not found

        Returns:
            datasource (dict): Returns the datasource reference with the type and the uid

        """
        if datasource is None:
            logging.error("The datasource of the panel query can not be found.")
            raise ValueError

        return {"type": datasource.get("type"), "uid": datasource.get("uid")}
