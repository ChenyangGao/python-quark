#!/usr/bin/env python3
# coding: utf-8

__all__ = ["QuarkClient", "check_response"]

from collections.abc import Callable, Iterable
from inspect import isawaitable
from typing import Any

from dicttools import KeyLowerDict


def get_request(request_kwargs: dict, /) -> Callable:
    request = request_kwargs.pop("request", None)
    if not request:
        from httpx_request import request
    request_kwargs.setdefault("parse", True)
    request_kwargs.setdefault("raise_for_status", False)
    return request


def check_response(resp, /):
    if isawaitable(resp):
        async def check():
            return check_response(await resp)
        return check()
    if resp.get("code", 0) or resp.get("status", 200) >= 400:
        raise OSError(5, resp)
    return resp


class QuarkClient:
    """夸克网盘客户端

    .. note::
        大部分接口的 ``base_url`` 参数可以填入以下链接之一

        - WEB端: https://drive-h.quark.cn
        - APP端: https://drive-m.quark.cn
        - 电脑端: https://drive-pc.quark.cn
    """

    def __init__(
        self, 
        /, 
        cookies: str = "", 
        params: None | dict = None, 
        headers: None | dict = None, 
    ):
        if params is None:
            params = {}
        self.params = params
        params.setdefault("pr", "ucpro")
        params.setdefault("fr", "pc")
        self.headers = headers = KeyLowerDict(headers or ())
        headers.setdefault("user-agent", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 QuarkPC/7.0.0 QuarkCloudDrivePC/7.0.0 quark-cloud-drive/5.0.0 Channel/pckk_other_ch")
        if cookies := cookies.strip():
            headers["cookie"] = cookies

    def __repr__(self, /) -> str:
        cls = type(self)
        params = self.params
        headers = self.headers
        return f"{cls.__module__}.{cls.__qualname__}({params=!r}, {headers=!r})"

    def request(
        self, 
        /, 
        url: str, 
        method: str = "GET", 
        **request_kwargs, 
    ):
        request = get_request(request_kwargs)
        params = request_kwargs.get("params")
        request_kwargs["params"] = dict(self.params)
        if params:
            request_kwargs["params"].update(params)
        if headers := request_kwargs.get("headers"):
            request_kwargs["headers"] = dict(self.headers)
            request_kwargs["headers"].update(headers)
        else:
            request_kwargs["headers"] = self.headers
        return request(url=url, method=method, **request_kwargs)

    def account_info(
        self, 
        /, 
        base_url: str = "https://pan.quark.cn", 
        **request_kwargs, 
    ):
        """账户信息
        """
        url = f"{base_url}/account/info"
        request_kwargs["headers"] = headers = dict(request_kwargs.get("headers", ()))
        headers["user-agent"] = ""
        return self.request(url, **request_kwargs)

    def api_version(
        self: Any = None, 
        /, 
        base_url: str = "https://pan.quark.cn", 
        **request_kwargs, 
    ):
        """接口版本

        .. note::
            可以作为 ``staticmethod`` 使用
        """
        if self is None:
            request = get_request(request_kwargs)
        else:
            request = self.request
        url = f"{base_url}/api/version"
        return request(url, **request_kwargs)

    def member_vip(
        self, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """VIP 信息
        """
        url = f"{base_url}/1/clouddrive/member?fetch_subscribe=true&fetch_identity=true"
        return self.request(url, **request_kwargs)

    #################### 压缩包 ####################

    def archive_preview_tree(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """压缩包预览

        :payload:
            - fid: str      💡 压缩包文件 id
            - pwd: str = "" 💡 压缩包密码
            - path_no: int = 0
            - remember_pwd: bool = False
            - _page: int = 1
            - _size: int = 100
        """
        url = f"{base_url}/1/clouddrive/archive/preview_tree"
        if not isinstance(payload, dict):
            payload = {"fid": payload}
        payload = {
            "_page": 1, 
            "_size": 100, 
            **payload, 
        }
        return self.request(url, "POST", json=payload, **request_kwargs)

    def archive_right_times(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """压缩包检查

        :payload:
            - fid: str 💡 压缩包文件 id
        """
        url = f"{base_url}/1/clouddrive/archive/right_times"
        if not isinstance(payload, dict):
            payload = {"fid": payload}
        return self.request(url, params=payload, **request_kwargs)

    def archive_unarchive(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """压缩包解压

        :payload:
            - fid: str      💡 压缩包文件 id
            - pwd: str = "" 💡 压缩包密码
            - select_mode: int = 0 💡 选择模式：0:全部解压 2:选择解压
            - path_no_list: list[int] = [] 💡 选择哪几个文件或目录进行解压
            - curr_path_no: int = 0
            - remember_pwd: bool = False
            - conflict_mode: int = 3
            - suffix_type: int = 0
            - to_pdir_fid: str = <default> 💡 解压到目录的 id
        """
        url = f"{base_url}/1/clouddrive/archive/unarchive"
        if not isinstance(payload, dict):
            payload = {"fid": payload}
        payload = {
            "conflict_mode": 3, 
            "select_mode": 0, 
            "suffix_type": 0, 
            **payload, 
        }
        return self.request(url, "POST", json=payload, **request_kwargs)

    #################### 签到 ####################

    def growth_info(
        self, 
        payload: dict = {"fr": "android"}, 
        /, 
        base_url: str = "https://drive-m.quark.cn", 
        **request_kwargs, 
    ):
        """签到信息

        .. note::
            也可以用请求头 ``headers`` 代替 ``payload``，此时需要传入

            .. code:: python

                {
                    "x-u-kps-wg": str,   # 对应 kps 或 kps_wg
                    "x-u-sign-wg": str,  # 对应 sign 或 sign_wg
                    "x-u-vcode": str, # 对应 vcode
                }

        :payload:
            - kps: str         💡 也可以写成 ``kps_wg``
            - sign: str        💡 签名，也可以写成 ``sign_wg``
            - vcode: int | str 💡 时间戳，单位：毫秒
        """
        url = f"{base_url}/1/clouddrive/capacity/growth/info"
        payload.setdefault("fr", "android")
        return self.request(url, params=payload, **request_kwargs)

    def growth_sign(
        self, 
        payload: dict = {"fr": "android"}, 
        /, 
        base_url: str = "https://drive-m.quark.cn", 
        **request_kwargs, 
    ):
        """执行签到

        .. caution::
            如果当天已经签过成功，再执行此接口，会报错 HTTP 400 Bad Request 错误

        .. note::
            也可以用请求头 ``headers`` 代替 ``payload``，此时需要传入

            .. code:: python

                {
                    "x-u-kps-wg": str,   # 对应 kps 或 kps_wg
                    "x-u-sign-wg": str,  # 对应 sign 或 sign_wg
                    "x-u-vcode": str, # 对应 vcode
                }

        :payload:
            - kps: str         💡 也可以写成 ``kps_wg``
            - sign: str        💡 签名，也可以写成 ``sign_wg``
            - vcode: int | str 💡 时间戳，单位：毫秒
        """
        url = f"{base_url}/1/clouddrive/capacity/growth/sign"
        payload.setdefault("fr", "android")
        return self.request(url, "POST", params=payload, json={"sign_cyclic": True}, **request_kwargs)

    #################### 分享 ####################

    def share_list(
        self: Any, 
        payload: None | dict = None, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """分享文件列表

        .. note::
            可以作为 ``staticmethod`` 使用

        :payload:
            - pwd_id: str
            - stoken: str
            - pdir_fid: str = "0"
            - fetch_relate_conversation: 0 | 1 = 0
            - force: 0 | 1 = 0
            - _page: int = 1
            - _size: int = 10
            - _fetch_banner: 0 | 1 = 0
            - _fetch_share: 0 | 1 = 0
            - _fetch_total: 0 | 1 = 0
            - _sort: str = "file_type:asc,updated_at:desc" 💡 排序依据:

                - file_type: 文件类型
                - file_name: 文件名称
                - updated_at: 修改时间
        """
        url = f"{base_url}/1/clouddrive/share/sharepage/detail"
        if payload is None:
            request = get_request(request_kwargs)
            payload = self
        else:
            request = self.request
            assert payload
        payload.setdefault("_sort", "file_type:asc,updated_at:desc")
        return request(url, params=payload, **request_kwargs)

    def share_search(
        self: Any, 
        payload: None | dict = None, 
        /, 
        base_url: str = "https://api-album.quark.cn", 
        **request_kwargs, 
    ):
        """搜索分享文件

        .. note::
            可以作为 ``staticmethod`` 使用

        :payload:
            - pwd_id: str
            - stoken: str
            - filters: list[dict] 💡 搜索内容

                .. code:: python

                    {
                        "value": ["a"], # 搜索关键词
                        "key": "q", 
                        "channel": "submit", 
                        "channel_type": "input", 
                        "context": "", 
                    }

            - page: int = 1
            - size: int = 50
            - sort_by: str = "rel"
            - search_type: str = ""
        """
        url = f"{base_url}/api/share/file/search?biz_scene=share-search"
        if payload is None:
            request = get_request(request_kwargs)
            payload = self
        else:
            request = self.request
            assert payload
        if "data" not in payload:
            payload = {"data": payload}
        return request(url, "POST", json=payload, **request_kwargs)

    def share_token(
        self: Any, 
        payload: None | str | dict = None, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """获取分享 token

        .. note::
            可以作为 ``staticmethod`` 使用

        :payload:
            - pwd_id: str
            - passcode: str = ""
        """
        url = f"{base_url}/1/clouddrive/share/sharepage/token"
        if payload is None:
            request = get_request(request_kwargs)
            payload = self
        else:
            request = self.request
            assert payload
        if not isinstance(payload, dict):
            payload = {"pwd_id": payload}
        return request(url, "POST", json=payload, **request_kwargs)

    def share_save(
        self, 
        payload: dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """转存分享文件

        :payload:
            - pwd_id: str
            - stoken: str
            - fid_list: list[str] = <default>
            - fid_token_list: list[str] = <default>
            - to_pdir_fid: str = ""
            - pdir_save_all: bool = True
            - pdir_fid: str = "0"
            - scene: str = "link"
        """
        url = f"{base_url}/1/clouddrive/share/sharepage/save"
        payload.setdefault("pdir_fid", "0")
        payload.setdefault("pdir_save_all", True)
        return self.request(url, "POST", json=payload, **request_kwargs)

    #################### 文件系统 ####################

    def fs_info(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """文件列表

        :payload:
            - fid: str
            - fetch_risk_file_name: 0 | 1 = 1
            - _fetch_full_path: 0 | 1 = 1
            - _fetch_image_info: 0 | 1 = 1
        """
        url = f"{base_url}/1/clouddrive/file/info"
        if not isinstance(payload, dict):
            payload = {"fid": payload}
        payload = {
            "fetch_risk_file_name": 1, 
            "_fetch_full_path": 1, 
            "_fetch_image_info": 1, 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def fs_info_path_list(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """通过路径获取信息

        .. caution::
            似乎只限于目录可用

        :payload:
            - file_path: list[str]
            - namespace: 0 | 1 = 0
        """
        url = f"{base_url}/1/clouddrive/file/info/path_list"
        if isinstance(payload, str):
            payload = {"file_path": [payload]}
        elif not isinstance(payload, dict):
            payload = {"file_path": list(payload)}
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_list(
        self, 
        payload: str | dict = "0", 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """文件列表

        :payload:
            - pdir_fid: str = "0"
            - check_dir_file: 0 | 1 = 0
            - check_series_dir: 0 | 1 = 1
            - fetch_all_file: 0 | 1 = 1
            - fetch_dir_file_num: str = "n"
            - fetch_risk_file_name: 0 | 1 = 1
            - last_view_file_size: 0 | 1 = 1
            - _page: int = 1
            - _size: int = 100
            - _fetch_sub_dirs: 0 | 1 = 0
            - _fetch_total: 0 | 1 = 1
            - _sort: str = "file_type:asc,updated_at:desc" 💡 排序依据:

                - file_type: 文件类型
                - file_name: 文件名称
                - updated_at: 修改时间
        """
        url = f"{base_url}/1/clouddrive/file/sort"
        if not isinstance(payload, dict):
            payload = {"pdir_fid": payload}
        payload = {
            "check_dir_file": 0, 
            "check_series_dir": 1, 
            "fetch_all_file": 1, 
            "fetch_dir_file_num": "n", 
            "fetch_risk_file_name": 1, 
            "last_view_file_size": 1, 
            "_page": 1, 
            "_size": 100, 
            "_fetch_sub_dirs": 0, 
            "_fetch_total": 1, 
            "_sort": "file_type:asc,updated_at:desc", 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def fs_list_cat(
        self, 
        payload: str | dict = "document", 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """文件列表

        :payload:
            - cat: str = "document"

                - "audio": 音频
                - "bt": BT种子
                - "document": 文档
                - "image": 图片
                - "video": 视频

            - _page: int = 1
            - _size: int = 100
            - _fetch_total: 0 | 1 = 1
            - _sort: str = "file_type:asc,updated_at:desc" 💡 排序依据:

                - file_type: 文件类型
                - file_name: 文件名称
                - updated_at: 修改时间
        """
        url = f"{base_url}/1/clouddrive/file/category"
        if not isinstance(payload, dict):
            payload = {"cat": payload}
        payload = {
            "_page": 1, 
            "_size": 100, 
            "_fetch_total": 1, 
            "_sort": "file_type:asc,updated_at:desc", 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def fs_download(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """获取下载链接

        .. note::
            下载时，需要携带 "cookie" 请求头。
            支持 "range" 请求头，分块下载时，如果每块 > 412058623 Bytes，那么即使是 VIP，也是限速的，因此我个人建议分块大小定在 100~300 MB 为宜

        :payload:
            - fids: list[str]
        """
        url = f"{base_url}/1/clouddrive/file/download"
        if isinstance(payload, str):
            payload = {"fids": [payload]}
        elif not isinstance(payload, dict):
            payload = {"fids": list(payload)}
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_mkdir(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """创建目录

        .. tips::
            `file_name` 和 `dir_path` 只需要提供其一即可

        :payload:
            - dir_path: str 💡 相对路径
            - file_name: str = "" 💡 文件名
            - pdir_fid: str = "0"
            - dir_init_lock: bool = False
        """
        url = f"{base_url}/1/clouddrive/file"
        if not isinstance(payload, dict):
            payload = {"dir_path": payload}
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_rename(
        self, 
        payload: dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """文件或目录改名

        :payload:
            - fid: str 💡 文件 id
            - file_name: str 💡 文件名
        """
        url = f"{base_url}/1/clouddrive/file/rename"
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_copy(
        self, 
        payload: dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """复制文件或目录

        :payload:
            - to_pdir_fid: str
            - filelist: list[str]
            - copy_source: int = 1
            - action_type: int = 2
        """
        url = f"{base_url}/1/clouddrive/file/copy"
        payload.setdefault("copy_source", 1)
        payload.setdefault("action_type", 2)
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_delete(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """文件或目录改名

        :payload:
            - filelist: list[str]
            - action_type: int = 2
            - exclude_fids: list[str] = []
        """
        url = f"{base_url}/1/clouddrive/file/delete"
        if isinstance(payload, str):
            payload = {"filelist": [payload]}
        elif not isinstance(payload, dict):
            payload = {"filelist": list(payload)}
        payload.setdefault("action_type", 2) # type: ignore
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_move(
        self, 
        payload: dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """移动文件或目录

        :payload:
            - to_pdir_fid: str
            - filelist: list[str]
            - action_type: int = 1
            - exclude_fids: list[str] = []
            - lock_concurr_op: 0 | 1 = 0
        """
        url = f"{base_url}/1/clouddrive/file/move"
        payload.setdefault("action_type", 1)
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_secret_move(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """移入或移出【隐私空间】

        :payload:
            - filelist: list[str]
            - to_pdir_fid: str = "2"
            - action_type: int = 2
            - exclude_fids: list[str] = []
            - isToRemoveFromPrivacySpace: bool = False 💡 是否移出【隐私空间】
            - lock_concurr_op: 0 | 1 = 0
        """
        url = f"{base_url}/1/clouddrive/secret/file/move"
        if isinstance(payload, str):
            payload = {"filelist": [payload]}
        elif not isinstance(payload, dict):
            payload = {"filelist": list(payload)}
        payload = {
            "to_pdir_fid": "2", 
            "action_type": 2, 
            "exclude_fids": [], 
            "isToRemoveFromPrivacySpace": False, 
            **payload, 
        }
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_search(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """搜索

        :payload:
            - q: str 💡 搜索关键词
            - _page: int = 1
            - _size: int = 100
            - _fetch_total: 0 | 1 = 1
            - _sort: str = "file_type:asc,updated_at:desc" 💡 排序依据:

                - file_type: 文件类型
                - file_name: 文件名称
                - updated_at: 修改时间
        """
        url = f"{base_url}/1/clouddrive/file/search"
        if not isinstance(payload, dict):
            payload = {"q": payload}
        payload = {
            "_page": 1, 
            "_size": 100, 
            "_fetch_total": 1, 
            "_sort": "file_type:asc,updated_at:desc", 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def fs_system_path(
        self, 
        payload: str | dict = "mybackup_dir", 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """系统目录

        :payload:
            - scene: str

                - "mybackup_dir": 我的备份
                - "transfer": 夸克快传
                - "offline": 来自：云收藏
                - "manual_upload": 夸克上传文件
                - ...

            - init: bool = False
        """
        url = f"{base_url}/1/clouddrive/file/system_path"
        if not isinstance(payload, dict):
            payload = {"scene": payload}
        payload.setdefault("init", False)
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_folder_list(
        self, 
        payload: int | dict = 1, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """【常用文件夹】的文件列表

        :payload:
            - page: int = 1
            - size: int = 100
            - fetch_pdir_name: 0 | 1 = 0
            - fetch_total: 0 | 1 = 0
            - sort: str = "updated_at:desc"
            - type: str = "drive_common"
        """
        url = f"{base_url}/1/clouddrive/folder/list"
        if not isinstance(payload, dict):
            payload = {"page": payload}
        payload = {
            "page": 1, 
            "size": 100, 
            "type": "drive_common", 
            "fetch_total": 0, 
            "sort": "updated_at:desc", 
            "fetch_pdir_name": 0, 
            **payload, 
        }
        return self.request(url, "POST", json=payload, **request_kwargs)

    def fs_folder_update(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """添加或取消【常用文件夹】

        :payload:
            - folder_id: str
            - status: 0 | 1 = 1
        """
        url = f"{base_url}/1/clouddrive/folder/update"
        if not isinstance(payload, dict):
            payload = {"folder_id": payload}
        payload.setdefault("status", 1)
        return self.request(url, "POST", json=payload, **request_kwargs)

    #################### 回收站 ####################

    def recycle_list(
        self, 
        payload: int | dict = 1, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """【回收站】文件列表

        :payload:
            - _page: int = 1
            - _size: int = 100
            - category: str = "" 💡 分类

                - "audio": 音频
                - "document": 文档
                - "image": 图片
                - "video": 视频
                - "package: 压缩包
                - "app: 安装包

            - file_type: 0 | 1 = <default> 💡 是否文件
            - fetch_pdir_file_name: 0 | 1 = 1
            - sort: str = "move_recycle_at:desc"
        """
        url = f"{base_url}/1/clouddrive/file/recycle/list"
        if not isinstance(payload, dict):
            payload = {"_page": payload}
        payload = {
            "_page": 1, 
            "_size": 100, 
            "fetch_pdir_file_name": 1, 
            "sort": "move_recycle_at:desc", 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def recycle_list_deep(
        self, 
        payload: int | dict = 1, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """回收站/文件恢复服务

        :payload:
            - _page: int = 1
            - _size: int = 100
            - category: str = "" 💡 分类

                - "audio": 音频
                - "document": 文档
                - "image": 图片
                - "video": 视频
                - "package: 压缩包
                - "app: 安装包

            - file_type: 0 | 1 = <default> 💡 是否文件
            - fetch_pdir_file_name: 0 | 1 = 1
            - sort: str = "move_recycle_at:desc"
        """
        url = f"{base_url}/1/clouddrive/file/deep_recycle/list"
        if not isinstance(payload, dict):
            payload = {"_page": payload}
        payload = {
            "_page": 1, 
            "_size": 100, 
            "fetch_pdir_file_name": 1, 
            "sort": "move_recycle_at:desc", 
            **payload, 
        }
        return self.request(url, params=payload, **request_kwargs)

    def recycle_recover(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """从【回收站】还原

        :payload:
            - record_list: list[str]
            - select_mode: int = 2
            - lock_concurr_op: 0 | 1 = 0
        """
        url = f"{base_url}/1/clouddrive/file/recycle/recover"
        if isinstance(payload, str):
            payload = {"record_list": [payload]}
        elif not isinstance(payload, dict):
            payload = {"record_list": list(payload)}
        payload.setdefault("select_mode", 2) # type: ignore
        return self.request(url, "POST", json=payload, **request_kwargs)

    def recycle_recover_deep(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """从【回收站】还原或删除

        :payload:
            - record_list: list[str]
            - select_mode: int = 2
            - lock_concurr_op: 0 | 1 = 0
            - only_recycle: bool = False 💡 如果为 False，则是还原，否则是删除
        """
        url = f"{base_url}/1/clouddrive/file/deep_recycle/recover"
        if isinstance(payload, str):
            payload = {"record_list": [payload]}
        elif not isinstance(payload, dict):
            payload = {"record_list": list(payload)}
        payload.setdefault("select_mode", 2) # type: ignore
        return self.request(url, "POST", json=payload, **request_kwargs)

    def recycle_remove(
        self, 
        payload: str | Iterable[str] | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """从【回收站】删除

        :payload:
            - record_list: list[str]
            - select_mode: int = 2
        """
        url = f"{base_url}/1/clouddrive/file/recycle/remove"
        if isinstance(payload, str):
            payload = {"record_list": [payload]}
        elif not isinstance(payload, dict):
            payload = {"record_list": list(payload)}
        payload.setdefault("select_mode", 2) # type: ignore
        return self.request(url, "POST", json=payload, **request_kwargs)

    #################### 任务进度 ####################

    def task_progress(
        self, 
        payload: str | dict, 
        /, 
        base_url: str = "https://drive-pc.quark.cn", 
        **request_kwargs, 
    ):
        """任务进度

        :payload:
            - task_id: str
            - retry_index: int = 0
        """
        url = f"{base_url}/1/clouddrive/task"
        if not isinstance(payload, dict):
            payload = {"task_id": payload}
        return self.request(url, params=payload, **request_kwargs)

