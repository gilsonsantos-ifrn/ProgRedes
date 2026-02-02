import socket, psutil, time, os, json

# --- Funções do Gerente (Manager) ---



# --- Funções do Agente (Agent) ---
def IpCheck():
    ip_address = input(
    "Informe o IP do gerente (ex: 192.168.1.1) \n" \
    "IP: ")
    try:
        socket.inet_aton(ip_address)
        print(f"{ip_address} é valido.")
        return ip_address  
    except socket.error:
        print(f"{ip_address} não é valido.")

# /procs {IP}
def GetProcs():
    process_list = []

    for proc in psutil.process_iter(['pid', 'name']):
        try:
            process_info = proc.info
            process_list.append({
                "pid": process_info['pid'],
                "nome": process_info['name']
            })
            
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

    procs_info_json = json.dumps(process_list, indent=4)
    return procs_info_json

# /procs {IP} {PID}
def GetEspecificProc(pid):
    try:
        proc = psutil.Process(pid)
        
        proc_info_json = {
            "ok": True,
            "pid": proc.pid,
            "nome": proc.name(),
            "path": proc.exe(),
            "mem": proc.memory_info().rss,  
            "cpu": proc.cpu_percent(interval=1),
            "connections": []
        }

        for conn in proc.connections(kind='inet'):
            remote_ip = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
            proc_info_json["connections"].append({
                "remote": remote_ip,
                "status": conn.status
            })

        return proc_info_json

    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        return {"ok": False}

# /topcpu {IP}
def GetTopCPU():
    processes = []
    for proc in psutil.process_iter(['pid']):
        try:
            proc.cpu_percent(interval=None)
            processes.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    time.sleep(1)

    cpu_list = []
    for proc in processes:
        try:
            perc = proc.cpu_percent(interval=None)
            cpu_list.append({
                "pid": proc.pid,
                "perc": perc
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    top_5 = sorted(cpu_list, key=lambda x: x['perc'], reverse=True)[:5]
    cpu_json = json.dumps(top_5, indent=4)
    return cpu_json

# /topmem
def GetTopMemory():
    mem_list = []
    
    for proc in psutil.process_iter(['pid', 'memory_info']):
        try:
            mem_bytes = proc.info['memory_info'].rss
            mem_mib = round(mem_bytes / (1024 ** 2), 2)
            
            mem_list.append({
                "pid": proc.info['pid'],
                "mem": mem_mib
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    top_5 = sorted(mem_list, key=lambda x: x['mem'], reverse=True)[:5]
    memory_json = json.dumps(top_5, indent=4)

    return memory_json

# /histcpu
def GetHistory():
    cpu_accumulator = {}
    samples = 12
    
    for proc in psutil.process_iter(['pid']):
        try:
            proc.cpu_percent(interval=None)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    for i in range(samples):
        time.sleep(5)  
        
        for proc in psutil.process_iter(['pid']):
            try:
                current_perc = proc.cpu_percent(interval=None)
                pid = proc.pid
                
                if pid in cpu_accumulator:
                    cpu_accumulator[pid] += current_perc
                else:
                    cpu_accumulator[pid] = current_perc
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

    final_list = []
    for pid, total_perc in cpu_accumulator.items():
        average_perc = round(total_perc / samples, 2)
        final_list.append({
            "pid": pid,
            "perc": average_perc
        })

    top_10 = sorted(final_list, key=lambda x: x['perc'], reverse=True)[:10]
    history_json = json.dumps(top_10, indent=4)

    return history_json

# /hardw
def GetHardware():

    cpu_freq = psutil.cpu_freq()

    virtual_mem = psutil.virtual_memory()
    
    root_path = 'C:\\' if os.name == 'nt' else '/'
    disk = psutil.disk_usage(root_path)
    
    boot_time_timestamp = psutil.boot_time()
    uptime_seconds = time.time() - boot_time_timestamp
    
    battery = psutil.sensors_battery()
    battery_status = f"{battery.percent}%" if battery else "N/A"

    hardware_info = {
        "cpu_cores": psutil.cpu_count(logical=True),
        "cpu_freq_mhz": round(cpu_freq.current, 2) if cpu_freq else "N/A",
        "ram_total_gib": round(virtual_mem.total / (1024**3), 2),
        "ram_available_gib": round(virtual_mem.available / (1024**3), 2),
        "disk_total_gib": round(disk.total / (1024**3), 2),
        "disk_used_percent": disk.percent,
        "uptime_seconds": int(uptime_seconds),
        "battery": battery_status
    }
    
    return hardware_info
