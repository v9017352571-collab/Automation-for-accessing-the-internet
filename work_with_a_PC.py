import subprocess


def manage_nftables_cli(ip: str, password: str, action: str = True):
    """
    Управляет nftables на удаленном ПК через системный SSH (требует sshpass).
    """
    if action:
        action = 'stop'
    else:
        action = 'start'

    command = f"systemctl {action} nftables"

    # Формируем команду для терминала.
    # -o StrictHostKeyChecking=no отключает запрос на подтверждение ключа хоста
    ssh_cmd = f"sshpass -p '{password}' ssh -o StrictHostKeyChecking=no root@{ip} '{command}'"

    try:
        # Выполняем команду в командной строке
        result = subprocess.run(ssh_cmd, shell=True, capture_output=True, text=True, timeout=10)

        if result.returncode == 0:
            print(f"[{ip}] Успешно: nftables переведен в статус '{action}'.")
        else:
            print(f"[{ip}] Ошибка: {result.stderr.strip()}")

    except subprocess.TimeoutExpired:
        print(f"[{ip}] Превышено время ожидания ответа от ПК.")
    except Exception as e:
        print(f"[{ip}] Системная ошибка: {e}")


def get_active_hosts(interface: str = None) -> list:
    """
    Сканирует сеть через arp-scan (намного быстрее ping).
    Требует: sudo apt install arp-scan
    """
    # Определяем интерфейс автоматически, если не указан
    if interface is None:
        result = subprocess.run(
            "ip route | grep default | awk '{print $5}'",
            shell=True, capture_output=True, text=True
        )
        interface = result.stdout.strip()[2::]

    # arp-scan --localnet сканирует всю локальную подсеть
    cmd = f"arp-scan --localnet --interface {interface}"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    active_hosts = []
    # Парсим вывод: каждая строка вида "192.168.1.50  aa:bb:cc:dd:ee:ff  Vendor"
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and '.' in parts[0]:  # Проверяем, что это IP
            active_hosts.append(parts[0])

    return active_hosts

if "__main__" == __name__:
    hosts = get_active_hosts()
    print(f"Найдено: {hosts}")
