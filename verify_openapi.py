import json
import os
import sys
from urllib.request import Request, urlopen


def _post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body)


def main() -> None:
    base_url = (os.environ.get("OPENAPI_BASE_URL") or "http://127.0.0.1:8001").rstrip("/")

    write_url = f"{base_url}/write_file"
    read_url = f"{base_url}/read_file"

    print("base_url:", base_url)

    try:
        write_result = _post_json(
            write_url,
            {
                "path": "verify_ping.txt",
                "content": "hello from verify_openapi.py",
                "overwrite": True,
                "mkdirs": True,
                "encoding": "utf-8",
            },
        )
        print("write_file result:")
        print(write_result)

        read_result = _post_json(
            read_url,
            {
                "path": "verify_ping.txt",
                "encoding": "utf-8",
            },
        )
        print("read_file result:")
        print(read_result)

        if read_result.get("content") != "hello from verify_openapi.py":
            raise SystemExit("Unexpected content in read_file result")

        print("OK")
    except Exception as e:
        print("ERROR:", repr(e), file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
