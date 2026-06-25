#!/usr/bin/env python3
# encoding: utf-8

__all__ = ["quark_sign", "quark_transfer"]

from collections.abc import Iterable

from ..client import QuarkClient, check_response


def quark_sign(
    client: QuarkClient, 
    mparams: None | dict = None, 
):
    """签到

    .. note::
        ``mparams`` 需要参数

            - kps: str         💡 也可以写成 ``kps_wg``
            - sign: str        💡 签名，也可以写成 ``sign_wg``
            - vcode: int | str 💡 时间戳，单位：毫秒

        可参考：https://as.js.cool/reference/quark/
    """
    return client.growth_sign(mparams or {})


def quark_transfer(
    client: QuarkClient, 
    links: str | Iterable[str], 
    count_start: int = 1, 
):
    """批量转存
    """
    if isinstance(links, str):
        links = links,
    for i, link in enumerate(links, count_start):
        print(f"\x1b[1;32m{i}\x1b[0m", link)
        pwd_id = link.partition("#")[0].rpartition("/")[-1]
        try:
            resp = client.share_token(pwd_id)
            check_response(resp)
            print(resp)
        except Exception as e:
            print(f"\x1b[1;31m[NA]\x1b[0m {type(e).__qualname__}: {e}", end="\n\n")
            continue
        stoken = resp["data"]["stoken"]
        payload = {"pwd_id": pwd_id, "stoken": stoken}
        resp = client.share_save(payload)
        status = "\x1b[1;31m[NA]\x1b[0m" if resp["code"] else "\x1b[1;32m[OK]\x1b[0m"
        print(status, resp, end="\n\n")

