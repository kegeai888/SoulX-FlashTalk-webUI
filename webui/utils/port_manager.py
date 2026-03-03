"""
端口管理工具模块
"""
import socket
import psutil
import time
from typing import Optional
from loguru import logger


def check_port_occupied(port: int) -> bool:
    """
    检查端口是否被占用

    Args:
        port: 端口号

    Returns:
        bool: True 表示端口被占用，False 表示端口空闲
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        result = sock.connect_ex(('127.0.0.1', port))
        return result == 0


def get_process_on_port(port: int) -> Optional[psutil.Process]:
    """
    获取占用指定端口的进程

    Args:
        port: 端口号

    Returns:
        Optional[psutil.Process]: 进程对象，如果没有找到则返回 None
    """
    for proc in psutil.process_iter(['pid', 'name', 'connections']):
        try:
            connections = proc.connections()
            for conn in connections:
                if conn.laddr.port == port:
                    return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return None


def kill_process_on_port(port: int, timeout: int = 5) -> bool:
    """
    优雅地终止占用指定端口的进程

    Args:
        port: 端口号
        timeout: 等待进程终止的超时时间（秒）

    Returns:
        bool: True 表示成功终止，False 表示失败
    """
    proc = get_process_on_port(port)
    if proc is None:
        logger.info(f"端口 {port} 未被占用")
        return True

    try:
        logger.info(f"发现进程 {proc.pid} ({proc.name()}) 占用端口 {port}，准备终止...")

        # 先尝试 SIGTERM（优雅终止）
        proc.terminate()

        # 等待进程终止
        try:
            proc.wait(timeout=timeout)
            logger.info(f"进程 {proc.pid} 已优雅终止")
            return True
        except psutil.TimeoutExpired:
            # 如果超时，强制 SIGKILL
            logger.warning(f"进程 {proc.pid} 未在 {timeout} 秒内终止，强制 kill...")
            proc.kill()
            proc.wait(timeout=2)
            logger.info(f"进程 {proc.pid} 已强制终止")
            return True

    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
        logger.error(f"终止进程失败: {e}")
        return False


def wait_for_port_release(port: int, timeout: int = 10, interval: float = 0.5) -> bool:
    """
    等待端口释放

    Args:
        port: 端口号
        timeout: 超时时间（秒）
        interval: 检查间隔（秒）

    Returns:
        bool: True 表示端口已释放，False 表示超时
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        if not check_port_occupied(port):
            logger.info(f"端口 {port} 已释放")
            return True
        time.sleep(interval)

    logger.error(f"等待端口 {port} 释放超时")
    return False


def ensure_port_available(port: int) -> bool:
    """
    确保端口可用（如果被占用则终止占用进程）

    Args:
        port: 端口号

    Returns:
        bool: True 表示端口可用，False 表示失败
    """
    if not check_port_occupied(port):
        logger.info(f"端口 {port} 可用")
        return True

    logger.warning(f"端口 {port} 被占用，尝试释放...")
    if kill_process_on_port(port):
        return wait_for_port_release(port)

    return False
