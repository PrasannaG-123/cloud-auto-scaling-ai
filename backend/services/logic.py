def process_value(cpu, memory, requests):
    if cpu > 70 or requests > 1000:
        return "Scale Up"
    elif cpu < 30:
        return "Scale Down"
    else:
        return "Normal"