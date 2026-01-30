import serial.tools.list_ports


def find_printer_port(vid=0x1FC9, pid=0x2014):
    try:
        ports = serial.tools.list_ports.comports()

        for port in ports:
            if port.vid and port.pid:
                # Comparar VID y PID
                if port.vid == vid and port.pid == pid:
                    return port.device

        return None

    except Exception as e:
        print(f"Error detectando impresora: {e}")
        return None
