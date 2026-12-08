import io
import logging
import os
import tempfile
import time

import pytest

global_tmp_dir = None


def pytest_addoption(parser):
    parser.addoption("--env", default="default", help="имя окружения для заголовка отчёта")
    parser.addoption("--run-network", action="store_true", help="run network tests")
    parser.addoption(
        "--run-demo-fail",
        action="store_true",
        help="запустить учебные тесты, которые специально падают",
    )

    grp = parser.getgroup("ssh")
    grp.addoption("--ssh-host", help="SSH host")
    grp.addoption("--ssh-user", help="SSH username")
    grp.addoption("--ssh-password", help="SSH password")
    grp.addoption("--ssh-port", type=int, default=22, help="SSH port")
    grp.addoption("--expected-hostname", help="Expected hostname to assert")


def pytest_configure(config):
    global global_tmp_dir
    global_tmp_dir = tempfile.mkdtemp(prefix="pytest_global_")
    config._global_tmp_dir = global_tmp_dir


def pytest_unconfigure(config):
    global global_tmp_dir
    if global_tmp_dir and os.path.isdir(global_tmp_dir):
        try:
            import shutil

            shutil.rmtree(global_tmp_dir)
        finally:
            global_tmp_dir = None


def pytest_collection_modifyitems(config, items):
    run_network = config.getoption("--run-network")
    run_demo_fail = config.getoption("--run-demo-fail")
    skip_network = pytest.mark.skip(reason="use --run-network to run")
    skip_demo = pytest.mark.skip(reason="use --run-demo-fail to see assertion diffs")

    for item in items:
        if "tests/integration/" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        if not run_network and "network" in item.keywords:
            item.add_marker(skip_network)
        if not run_demo_fail and "demo_fail" in item.keywords:
            item.add_marker(skip_demo)

    items.sort(key=lambda it: ("slow" in it.keywords, str(it.fspath), it.name))


def pytest_generate_tests(metafunc):
    module_name = getattr(metafunc.module, "__name__", "")
    if "test_arith" not in module_name:
        return
    if {"a", "b", "expected"} <= set(metafunc.fixturenames):
        cases = [
            (1, 2, 3),
            (2, 2, 4),
            (10, 5, 15),
            (0, 5, 5),
            (-1, 1, 0),
        ]
        ids = [f"{a}+{b}={exp}" for a, b, exp in cases]
        metafunc.parametrize(("a", "b", "expected"), cases, ids=ids)


def pytest_runtest_setup(item):
    item._runtest_start = time.perf_counter()
    print(f"\n[HOOK setup] Preparing to run: {item.nodeid}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    print(f"[HOOK call] About to call test: {item.nodeid}")
    start = time.perf_counter()
    yield
    duration = time.perf_counter() - start
    print(f"[HOOK call] Finished call: {item.nodeid} (duration: {duration:.4f}s)")


def pytest_runtest_teardown(item, nextitem):
    if hasattr(item, "_runtest_start"):
        total = time.perf_counter() - item._runtest_start
        print(f"[HOOK teardown] Completed: {item.nodeid} (total: {total:.4f}s)")
    else:
        print(f"[HOOK teardown] Completed: {item.nodeid}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        if "run_ssh" in getattr(item, "funcargs", {}):
            fn = item.funcargs.get("run_ssh")
            if fn and hasattr(fn, "_paramiko_buf"):
                text = fn._paramiko_buf.getvalue()
                rep.sections.append(("paramiko log", text if text.strip() else "<empty>"))
            else:
                rep.sections.append(("paramiko log", "run_ssh fixture not used"))


def pytest_report_header(config):
    env = config.getoption("--env")
    return f"Project: pytest-test | ENV={env}"


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    tr = terminalreporter
    total = tr._numcollected if hasattr(tr, "_numcollected") else "?"
    passed = len(tr.stats.get("passed", []))
    failed = len(tr.stats.get("failed", []))
    skipped = len(tr.stats.get("skipped", []))
    tr.write_sep("-", f"Summary: collected={total} passed={passed} failed={failed} skipped={skipped}")


def pytest_assertrepr_compare(op, left, right):
    if op == "==" and isinstance(left, (int, float)) and isinstance(right, (int, float)):
        lines = ["numbers differ:"]
        lines.append(f"  left : {left!r}")
        lines.append(f"  right: {right!r}")
        diff = right - left
        lines.append(f"  diff (right - left): {diff!r}")
        if isinstance(left, float) or isinstance(right, float):
            denom = max(1.0, abs(right))
            rel = abs(diff) / denom
            lines.append(f"  abs diff: {abs(diff):.17g}, rel≈{rel:.3e} (vs right)")
            lines.append("  tip: for floats use pytest.approx(...)")
        return lines
    return None


@pytest.fixture
def project_name():
    return "pytest-test"


@pytest.fixture(scope="session")
def ssh_params(pytestconfig):
    host = pytestconfig.getoption("--ssh-host")
    user = pytestconfig.getoption("--ssh-user")
    password = pytestconfig.getoption("--ssh-password")
    port = pytestconfig.getoption("--ssh-port")
    expected = pytestconfig.getoption("--expected-hostname")

    if not host or not user:
        pytest.skip("Нужно задать --ssh-host и --ssh-user")

    return {
        "host": host,
        "user": user,
        "password": password,
        "port": port,
        "expected": expected,
    }


@pytest.fixture(scope="session")
def ssh(ssh_params):
    paramiko = pytest.importorskip("paramiko")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    kw = dict(
        hostname=ssh_params["host"],
        username=ssh_params["user"],
        port=ssh_params["port"],
        timeout=10,
        allow_agent=True,
        look_for_keys=True,
    )
    if ssh_params["password"]:
        kw["password"] = ssh_params["password"]
        kw["look_for_keys"] = False

    client.connect(**kw)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def run_ssh(ssh, request):
    buf = io.StringIO()
    handler = logging.StreamHandler(buf)
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(name)s %(levelname)s: %(message)s")
    )

    logger = logging.getLogger("paramiko")
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    logger.propagate = False

    def _run(cmd: str, timeout: int = 10):
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors="replace").strip()
        err = stderr.read().decode(errors="replace").strip()
        rc = stdout.channel.recv_exit_status()
        return rc, out, err

    _run._paramiko_buf = buf
    _run._paramiko_handler = handler
    _run._paramiko_logger = logger

    def fin():
        logger.removeHandler(handler)
        handler.flush()

    request.addfinalizer(fin)
    return _run
