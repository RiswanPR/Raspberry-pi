#!/usr/bin/env python3
import serial
import requests
import time

# Flask server URL
URL = "http://192.168.31.155:5000/gps_update"

# Serial port configuration
SERIAL_PORT = "/dev/serial0"
BAUD_RATE = 9600
TIMEOUT = 1  # seconds

def parse_nmea(sentence):
    """
    Parse NMEA sentence and return (lat, lon) in decimal degrees
    Only handles GPGGA or GPRMC sentences
    """
    try:
        parts = sentence.split(',')
        if sentence.startswith('$GPGGA') and parts[2] and parts[4]:
            lat = float(parts[2])
            lon = float(parts[4])
            lat_deg = int(lat / 100)
            lat_min = lat - (lat_deg * 100)
            lon_deg = int(lon / 100)
            lon_min = lon - (lon_deg * 100)
            latitude = lat_deg + lat_min / 60
            longitude = lon_deg + lon_min / 60
            if parts[3] == 'S':
                latitude = -latitude
            if parts[5] == 'W':
                longitude = -longitude
            return latitude, longitude
        elif sentence.startswith('$GPRMC') and parts[3] and parts[5]:
            lat = float(parts[3])
            lon = float(parts[5])
            lat_deg = int(lat / 100)
            lat_min = lat - (lat_deg * 100)
            lon_deg = int(lon / 100)
            lon_min = lon - (lon_deg * 100)
            latitude = lat_deg + lat_min / 60
            longitude = lon_deg + lon_min / 60
            if parts[4] == 'S':
                latitude = -latitude
            if parts[6] == 'W':
                longitude = -longitude
            return latitude, longitude
    except (ValueError, IndexError):
        return None

def main():
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT)
        print(f"📡 Reading GPS data from {SERIAL_PORT} and sending to {URL}")
        while True:
            line = ser.readline().decode('ascii', errors='ignore').strip()
            if not line:
                continue  # ignore blank lines
            gps_data = parse_nmea(line)
            if gps_data:
                lat, lon = gps_data
                payload = {"lat": lat, "lon": lon}
                try:
                    res = requests.post(URL, json=payload, timeout=5)
                    print(f"Sent: {payload} -> Status: {res.status_code}")
                except requests.exceptions.RequestException as e:
                    print(f"Error sending data: {e}")
            time.sleep(1)  # wait 1 second before next read
    except serial.SerialException as e:
        print(f"Serial error: {e}")
    except KeyboardInterrupt:
        print("\nExiting GPS sender.")

if __name__ == "__main__":
    main()

