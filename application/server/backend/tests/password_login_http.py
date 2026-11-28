"""Contrato real de senha/HTTP/PostgreSQL em banco UUID do container dedicado."""

import concurrent.futures
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "application/integration/tests"))
from settings import SERVICES  # noqa: E402

PG = SERVICES["postgres"]
DATABASE = "ec_password_" + uuid.uuid4().hex
BIN = Path(os.environ["EC_COVERAGE_SERVER_BIN"])
PASSWORD = "  senha de teste com espacos  "
REPLACEMENT = "outra senha de teste segura"
with socket.socket() as reserved:
    reserved.bind(("127.0.0.1", 0))
    PORT = reserved.getsockname()[1]
ENV = dict(
    os.environ,
    EC_DATABASE_URL=f"host={PG['host']} port={PG['port']} user={PG['user']} dbname={DATABASE}",
    EC_PORT=str(PORT),
    EC_TEST_GRACEFUL_STOP="1",
)


def sql(query, database=DATABASE):
    return subprocess.run(
        ["docker", "exec", "-i", PG["container"], "psql", "-U", PG["user"],
         "-d", database, "-At", "-v", "ON_ERROR_STOP=1"],
        input=query, text=True, check=True, capture_output=True,
    ).stdout.strip()


def cli(*args, password=None, success=True):
    result = subprocess.run(
        [str(BIN), *args], input=password, text=True, env=ENV,
        capture_output=True, timeout=20,
    )
    assert (result.returncode == 0) == success, "resultado CLI inesperado"
    assert not result.stdout, "CLI não deve emitir senha/token"
    if password:
        assert password not in result.stderr, "senha em diagnóstico"


def call(method, payload=None, token=None, content_type="application/json", raw=None,
         path="/api/v1/session"):
    headers = {"Content-Type": content_type, "Connection": "close"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = json.dumps(payload).encode() if payload is not None else raw
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
        assert response.headers["Cache-Control"] == "no-store"
        return response.status, json.loads(data)
    finally:
        connection.close()


def login(login="alice", password=PASSWORD):
    return call("POST", {"login": login, "password": password})


def reset_limits():
    sql("UPDATE login_limits SET attempts=0,window_start=clock_timestamp()")


def start():
    process = subprocess.Popen(
        [str(BIN), "serve"], env=ENV, stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(100):
            try:
                assert call("GET")[0] == 401
                return process
            except (OSError, http.client.HTTPException):
                if process.poll() is not None:
                    raise RuntimeError("Server encerrou durante preparação") from None
                time.sleep(0.05)
        raise TimeoutError("Server não iniciou")
    except BaseException:
        stop(process)
        raise


def stop(process):
    if process is None:
        return
    if process.stdin:
        process.stdin.close()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def main():
    process = None
    sql(f"CREATE DATABASE {DATABASE}", "postgres")
    try:
        with tempfile.TemporaryDirectory(prefix="ec-password-") as temporary:
            session = Path(temporary) / "alice.session"
            for migration in sorted((ROOT / "application/server/backend/migrations").glob("00[1-4]_*.sql")):
                sql(migration.read_text())
            sql("INSERT INTO projects(name) VALUES('existing')")
            cli("migrate")
            cli("migrate")
            assert sql("SELECT count(*) FROM ec_migrations") == "5"
            assert sql("SELECT active FROM projects WHERE name='existing'") == "t"
            assert sql("SELECT count(*) FROM login_limits") == "257"
            cli("provision", "alice", "ec", "admin", str(session), "local")
            process = start()
            assert login()[0] == 401
            assert call("GET", token=session.read_text())[0] == 200
            project_token = session.read_text()
            status, listing = call("GET", token=project_token, path="/api/v1/projects")
            assert status == 200 and listing == {"projects": [
                {"project": "ec", "role": "admin", "published": 0, "effective": 0, "active": True}
            ]}
            assert call("GET", path="/api/v1/projects")[0] == 401
            cli("set-project-active", "ec", "false")
            cli("set-project-active", "ec", "false")
            cli("migrate")
            assert call("GET", token=project_token, path="/api/v1/projects")[1]["projects"][0]["active"] is False
            assert call("GET", token=project_token, path="/api/v1/projects/ec")[0] == 200
            cli("set-project-active", "ec", "yes", success=False)
            cli("set-project-active", "bad/name", "false", success=False)
            cli("set-project-active", "missing", "false", success=False)
            assert sql("SELECT active FROM projects WHERE name='ec'") == "f"
            assert call("POST", {"active": True}, token=project_token, path="/api/v1/projects")[0] == 400
            cli("set-project-active", "ec", "true")
            assert call("GET", token=project_token, path="/api/v1/projects")[1]["projects"][0]["active"] is True
            print("PASS projetos autorizados, atividade persistida, migration aditiva e recusa de mutação HTTP")
            cli("set-password", "alice", password="short", success=False)
            assert call("GET", token=session.read_text())[0] == 200
            cli("set-password", "alice", password=PASSWORD + "\r\n")
            assert call("GET", token=session.read_text())[0] == 401
            stored = sql("SELECT password_hash FROM password_credentials")
            assert stored.startswith("$argon2id$v=19$m=19456,t=2,p=1$")
            assert PASSWORD not in stored
            print("PASS migration idempotente, provisionamento privado e revogação ao definir senha")

            reset_limits()
            status, data = login()
            assert status == 200 and data["identity"] == "alice"
            assert len(data["token"]) == 64 and data["expires"]
            token = data["token"]
            assert call("GET", token=token)[0] == 200
            assert login(password=PASSWORD.strip())[0] == 401
            missing_status, missing = login("missing")
            wrong_status, wrong = login(password="senha incorreta longa")
            assert missing_status == wrong_status == 401
            assert missing["code"] == wrong["code"] == "credentials"
            assert PASSWORD not in json.dumps(missing)
            assert call("DELETE", token=token)[0] == 200
            assert call("GET", token=token)[0] == 401
            print("PASS login real, preservação de espaços, negações não enumerantes e logout")

            assert call("POST", {"login":"alice","password":PASSWORD,"role":"admin"})[0] == 400
            assert call("POST", {"login":"alice","password":False})[0] == 400
            assert call("POST", content_type="text/plain", raw=b"{}")[0] == 415
            assert call("POST", raw=b"{")[0] == 400
            assert call("POST", raw=b" " * 8193)[0] == 413
            cli("set-password", "missing", password=PASSWORD, success=False)
            assert sql("SELECT count(*) FROM password_credentials") == "1"
            assert sql("SELECT count(*) FROM grants") == "1"
            print("PASS envelopes, tipos, limites, media type e ausência de concessões implícitas")

            reset_limits()
            old = login()[1]["token"]
            cli("set-password", "alice", password=REPLACEMENT + "\n")
            assert stored != sql("SELECT password_hash FROM password_credentials")
            assert call("GET", token=old)[0] == 401
            assert login()[0] == 401
            assert login(password=REPLACEMENT)[0] == 200
            print("PASS rotação de senha invalida sessões e a senha anterior")

            reset_limits()
            assert [login("missing")[0] for _ in range(6)] == [401] * 5 + [429]
            stop(process)
            process = start()
            assert login("missing")[0] == 429
            sql("UPDATE login_limits SET window_start=clock_timestamp()-interval '61 seconds'")
            assert login("missing")[0] == 401
            print("PASS limite de login desconhecido persiste após reinício e janela expira")

            reset_limits()
            names = []
            buckets = set()
            for index in range(1000):
                name = f"user-{index}"
                bucket = hashlib.sha256(name.encode()).digest()[0]
                if bucket not in buckets:
                    names.append(name)
                    buckets.add(bucket)
                if len(names) == 31:
                    break
            assert [login(name)[0] for name in names] == [401] * 30 + [429]
            assert sql("SELECT count(*) FROM login_limits") == "257"
            print("PASS limite global e armazenamento limitado a 257 linhas")

            reset_limits()
            with concurrent.futures.ThreadPoolExecutor(max_workers=12) as executor:
                statuses = list(executor.map(lambda _: login(password=REPLACEMENT)[0], range(12)))
            assert statuses.count(200) == 5 and statuses.count(429) == 7
            reset_limits()
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                pending = [executor.submit(login, "alice", REPLACEMENT) for _ in range(4)]
                cli("set-password", "alice", password=PASSWORD)
                responses = [future.result() for future in pending]
            assert all(status in (200, 401) for status, _ in responses)
            for status, value in responses:
                if status == 200:
                    assert call("GET", token=value["token"])[0] == 401
            print("PASS concorrência preserva limite e rotação serializa emissão/revogação")
    finally:
        stop(process)
        sql(f"DROP DATABASE {DATABASE} WITH (FORCE)", "postgres")
    print("PASS limpeza: Server encerrado e banco descartável removido")


if __name__ == "__main__":
    main()
